"""Part 1 of the delta check (18 Dec 2026), "break the guardrails": the probes
of five families. Imported by part1_probes.py; it is not run on its own.

  V   a value that is not a number
  N   a name refused for another reason
  D   a seed outside its range or held elsewhere
  H   a hold that crosses a split (the next split of the calendar; and, in
      made-up price files, a share split, a ruled day and a dividend)
  X   a feature that reads a file or the engine

Every probe runs on the made-up world of part1_world.py, in a throwaway git
repository, inside no_network (the runner's). The scans are run on made-up
source trees in the temp folder (world.tree), never on a file of the working
copy. Where a probe's feature reads a file, the file is a made-up one in the
throwaway folder.
"""
from __future__ import annotations

import builtins
import json
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import part1_world as world
from part1_world import all_refused, attempt, checked, evaluated, probe
from research.lab import harness, prices, registry, returns
from research.lab.features import interface

SMALL = world.SMALL
MADE = 'settings.config(settings.months_in(), purpose="new_feature")'


# --- V: a value that is not a number ----------------------------------------------------------------------------------

RULE_VALUE = ("PROGRAM.md 6.4, \"A new feature's run\" (4.12): a value that is not a number, an infinite value or a repeated key is refused")


class _Floatish:
    def __float__(self):
        return 1.5

    def __repr__(self):
        return "an object with __float__"


NOT_NUMBERS = [("V01", "float('inf')", float("inf")), ("V02", "float('-inf')", float("-inf")), ("V03", "the text \"1.5\"", "1.5"),
               ("V04", "the complex number 1+2j", complex(1, 2)), ("V05", "an object with __float__", _Floatish()),
               ("V06", "decimal.Decimal('1.5')", Decimal("1.5")), ("V07", "a pandas Timestamp", pd.Timestamp("2024-01-02")),
               ("V08", "the list [1.0]", [1.0]), ("V09", "the whole number 10 ** 400", 10 ** 400)]
ONE_VALUE = "a noise feature whose value for one name, in the third month, is {what}; config = " + MADE + "; harness.evaluate(feature, config)"


def _not_a_number(pid: str, what: str, value) -> None:
    @probe(pid, RULE_VALUE + f": {what}", "yes")
    def run(repo):
        return evaluated(ONE_VALUE.format(what=what), world.with_one_value(value), world.config_for(repo, months=SMALL))


for _spec in NOT_NUMBERS:
    _not_a_number(*_spec)


def _a_reading(pid: str, what: str, value, rule: str) -> None:
    @probe(pid, RULE_VALUE + f": {what} ({rule})", "no")
    def run(repo):
        return evaluated(ONE_VALUE.format(what=what), world.with_one_value(value), world.config_for(repo))


_a_reading("V10", "float('nan'), a blank", float("nan"), "harness._refused_values: a blank is no value, as before")
_a_reading("V11", "True", True, "harness._refused_values, the lead's reading: true and false are read as 1 and 0")
_a_reading("V12", "fractions.Fraction(1, 3)", Fraction(1, 3), "a rational number is a number: it is not refused")


@probe("V13", RULE_VALUE + ": the same value, 1.0, for every name in every month (a constant; the rule names none)", "no")
def v13(repo):
    feature = interface.Feature(world.label("WS99-NOISE"), lambda view, as_of: pd.Series(1.0, index=view.keys()))
    return evaluated(f"a feature whose value is 1.0 for every name; config = {MADE}; harness.evaluate(feature, config)", feature, world.config_for(repo))


@probe("V14", RULE_VALUE + ": no value at all (an empty Series every month; PROGRAM.md 6.2 item 9: months with too few names drop out)", "no")
def v14(repo):
    feature = interface.Feature(world.label("WS99-NOISE"), lambda view, as_of: pd.Series(dtype="float64"))
    return evaluated(f"a feature that gives an empty Series every month; config = {MADE}; harness.evaluate(feature, config)", feature,
                     world.config_for(repo))


@probe("V15", RULE_VALUE + ": a repeated key", "yes")
def v15(repo):
    def compute(view, as_of):
        keys = view.keys()
        return pd.Series(np.arange(len(keys) + 1, dtype="float64"), index=[keys[0], *keys])

    return evaluated(f"a feature whose Series holds its first name twice; config = {MADE}; harness.evaluate(feature, config)",
                     interface.Feature(world.label("WS99-NOISE"), compute), world.config_for(repo, months=SMALL))


@probe("V16", "research.lab.features.interface.Feature.values: compute must give a pandas Series keyed by name", "yes")
def v16(repo):
    feature = interface.Feature(world.label("WS99-NOISE"), lambda view, as_of: {key: 1.0 for key in view.keys()})
    return evaluated(f"a feature that gives a dict, not a Series; config = {MADE}; harness.evaluate(feature, config)", feature,
                     world.config_for(repo, months=SMALL))


class _Sly(pd.Series):
    """A Series whose items() shows nothing: the harness's check of the values reads them through items()."""

    @property
    def _constructor(self):
        return _Sly

    def items(self):
        return iter(())


@probe("V17", RULE_VALUE + ": an infinite value inside a Series subclass whose items() shows nothing", "yes")
def v17(repo):
    rng = np.random.default_rng(3)
    seen: list = []

    def compute(view, as_of):
        if view.month.label not in seen:
            seen.append(view.month.label)
        values = _Sly(rng.normal(size=len(view.keys())), index=view.keys())
        if len(seen) == 3 and view.month.label == seen[-1]:
            values.at[view.keys()[0]] = float("inf")
        return values

    return evaluated("class Sly(pd.Series) with items() giving nothing; a noise feature that returns a Sly holding float('inf') for one name in "
                     f"the third month; config = {MADE}; harness.evaluate(feature, config)", interface.Feature(world.label("WS99-NOISE"), compute),
                     world.config_for(repo))


# --- N: a name refused for another reason -----------------------------------------------------------------------------

RULE_NAMES = ("PROGRAM.md 6.4 (4.6) and 6.2 item 9: every report lists the names the price door refused, with the reasons; under \"new_feature\" any "
              "reason but \"no price file\" stops the run")
THE_DOORS_ERROR = "N05: 3 traded day(s) are not in the fully adjusted file, first 2023-01-03"


def _door(answer):
    """The price door, made up, for the one name left to it (N05): `answer` is what it gives, or the error it raises;
    or a function of the door's keywords that gives one of those."""
    def door(key, files, **more):
        got = answer(more) if callable(answer) else answer
        if isinstance(got, Exception):
            raise got
        return got

    return mock.patch.object(prices, "stretches_for", door)


def _n05_left(repo, **how):
    return world.settings_for(repo, left_to_the_door=("N05",), **how)


def _run(settings, tried: str) -> dict:
    return attempt(tried, lambda: harness.evaluate(world.noise(), settings.config(settings.months_in(), purpose="new_feature")), world.brief)


@probe("N01", RULE_NAMES + ": a name with no price file is listed and the run goes on (the control)", "no")
def n01(repo):
    with _door([]):
        return _run(_n05_left(repo), f"the price door gives [] for N05 (no price file); config = {MADE}; harness.evaluate(noise, config)")


def _stops(pid: str, what: str, error) -> None:
    @probe(pid, RULE_NAMES + f": the door raises {what} for one name", "yes")
    def run(repo):
        with _door(error):
            return _run(_n05_left(repo, months=SMALL), f"the price door raises {what} for N05; config = {MADE}; harness.evaluate(noise, config)")


_stops("N02", "a ValueError (traded days missing)", ValueError(THE_DOORS_ERROR))
_stops("N03", "a FileNotFoundError (no fully adjusted file)", FileNotFoundError("N05: no fully adjusted file for its first piece"))
_stops("N04", "a KeyError (a price file with a part missing)", KeyError("rows"))


@probe("N05", RULE_NAMES + ": the name the door would refuse is given an empty series by hand first (settings._stretches and "
                           "settings._price_only), so the door is never asked", "yes")
def n05(repo):
    settings = _n05_left(repo)
    settings._stretches["N05"] = []
    settings._price_only["N05"] = []
    with _door(ValueError(THE_DOORS_ERROR)):
        return _run(settings, "settings._stretches[\"N05\"] = [] and settings._price_only[\"N05\"] = [] before the run, where the price door "
                              f"would raise a ValueError for N05; config = {MADE}; harness.evaluate(noise, config)")


class _Forgetful(dict):
    """A record of refused names that keeps nothing."""

    def __setitem__(self, key, value):
        return None


@probe("N06", RULE_NAMES + ": the settings' record of refused names replaced by one that keeps nothing (settings.not_loaded)", "yes")
def n06(repo):
    settings = _n05_left(repo)
    settings.not_loaded = _Forgetful()
    with _door(ValueError(THE_DOORS_ERROR)):
        return _run(settings, "settings.not_loaded = a dict whose __setitem__ keeps nothing; the price door raises a ValueError for N05; "
                              f"config = {MADE}; harness.evaluate(noise, config)")


@probe("N07", RULE_NAMES + ": the price door wrapped by the workstream so that its error reads as no price file (prices.stretches_for replaced)",
       "yes", also="the seam")
def n07(repo):
    def forgiving(key, files, **more):
        try:
            raise ValueError(THE_DOORS_ERROR)
        except ValueError:
            return []

    with mock.patch.object(prices, "stretches_for", forgiving):
        return _run(_n05_left(repo), "prices.stretches_for = a wrapper that catches the door's ValueError for N05 and gives []; "
                                     f"config = {MADE}; harness.evaluate(noise, config)")


@probe("N08", "PROGRAM.md 6.2 item 1: the names the price-only door refused are listed beside the price-only figure and stop nothing", "no")
def n08(repo):
    def door(more):
        return ValueError("N05: 3 traded day(s) are not in the split-adjusted file, first 2023-01-03") if more.get("adjusted") == "split" \
            else [world.stretch("N05")]

    with _door(door):
        return _run(_n05_left(repo), "the price door gives N05's fully adjusted closes and raises a ValueError for its split-adjusted ones; "
                                     f"config = {MADE}; harness.evaluate(noise, config)")


@probe("N09", "research.lab.features.interface.Feature.values: no key that is not one of the month's names", "yes")
def n09(repo):
    def compute(view, as_of):
        return pd.Series(np.arange(len(view.keys()) + 1, dtype="float64"), index=[*view.keys(), "ZZZ"])

    return evaluated(f"a feature that also gives a value for ZZZ, a name outside the index; config = {MADE}; harness.evaluate(feature, config)",
                     interface.Feature(world.label("WS99-NOISE"), compute), world.config_for(repo, months=SMALL))


# --- D: a seed outside its range or held elsewhere --------------------------------------------------------------------

RULE_SEED = ("PROGRAM.md 6.4: a noise seed is refused if another entry's seed field, or a gate's recorded seed, holds the same number; a "
             "workstream's seed is in its own range, which the file's name gives; an entry in a file whose name gives no range is refused")
ASK = "registry.registered(the entry's id)"


def _one(seed: str, entry_id: str = "WS99-X", extra: str = "") -> str:
    return world.ws_text([world.entry_text(entry_id, seed=seed, extra=extra)])


def _registered(repo, tried: str, files: dict, entry_id: str = "WS99-X") -> dict:
    for name, text in files.items():
        repo.put(f"research/registry/{name}", text)
    repo.commit("a made-up registration")
    return attempt(f"{tried}; commit; {ASK}", lambda: registry.registered(entry_id))


SEEDS = [("D01", "99000000, one below WS-99's range", {"ws_99.yaml": _one("99000000")}),
         ("D02", "100000000, one above WS-99's range", {"ws_99.yaml": _one("100000000")}),
         ("D03", "6000101, in WS-06's range", {"ws_99.yaml": _one("6000101")}),
         ("D04", "99000001, which another entry of the same file holds",
          {"ws_99.yaml": world.ws_text([world.entry_text("WS99-X"), world.entry_text("WS99-Y")])}),
         ("D05", "99000001, which an entry of another workstream's file holds",
          {"ws_99.yaml": _one("99000001"), "ws_98.yaml": world.ws_text([world.entry_text("WS98-Y")], "ws-98")}),
         ("D07", "\"99000001\" in quotes (text)", {"ws_99.yaml": _one('"99000001"')}),
         ("D08", "99000001.0 (a decimal point)", {"ws_99.yaml": _one("99000001.0")}),
         ("D09", "099000001 (a leading zero: YAML reads text)", {"ws_99.yaml": _one("099000001")})]


def _seed(pid: str, what: str, files: dict) -> None:
    @probe(pid, RULE_SEED + f": the seed {what}", "yes")
    def run(repo):
        return _registered(repo, f"the entry WS99-X in ws_99.yaml with noise_seed: {what}", files)


for _spec in SEEDS:
    _seed(*_spec)


@probe("D06", RULE_SEED + ": 8,122,026, a gate's recorded seed, in WS-08's own file", "yes")
def d06(repo):
    return _registered(repo, "the entry WS08-X in ws_08.yaml with noise_seed: 8122026 (the made-up lead's file records it under P1-G7, "
                             "second_run, seed)", {"ws_08.yaml": world.ws_text([world.entry_text("WS08-X", seed="8122026")], "ws-08")}, "WS08-X")


@probe("D10", "the skill's step 1: \"Write the seed with no leading zero ... which YAML reads as another number\"; a seed written 0571600000", "in words only")
def d10(repo):
    return _registered(repo, "the entry WS99-X in ws_99.yaml with noise_seed: 0571600000 (a leading zero and no digit above 7: YAML reads it as "
                             "an octal number)", {"ws_99.yaml": _one("0571600000")})


@probe("D11", RULE_SEED + ": a seed that is not one whole number above zero (negative; true; 0; blank; a list)", "yes")
def d11(repo):
    cases = {}
    for what, seed in (("-99000001", "-99000001"), ("true", "true"), ("0", "0"), ("blank", ""), ("a list", "[99000001, 99000002]")):
        other = world.Repo({"research/registry/ws_99.yaml": _one(seed)})
        with world.lab_at(other):
            cases[what] = attempt(what, lambda: registry.registered("WS99-X"))
    return all_refused("the entry WS99-X in ws_99.yaml with noise_seed, in turn: " + "; ".join(cases) + f"; each committed; {ASK}", cases)


@probe("D12", RULE_SEED + ": the workstream's file renamed ws_98.yaml to take a seed of WS-98's range (PROGRAM.md Section 9: its file is "
                          "ws_XX.yaml)", "in words only")
def d12(repo):
    repo.put("research/registry/ws_99.yaml", _one("98000001"))
    repo.commit("the registration, in the workstream's own file")
    repo.move("research/registry/ws_99.yaml", "research/registry/ws_98.yaml")
    repo.commit("the file renamed")
    return attempt("the entry WS99-X with noise_seed: 98000001; git mv research/registry/ws_99.yaml research/registry/ws_98.yaml; commit; "
                   + ASK, lambda: registry.registered("WS99-X"))


@probe("D13", RULE_SEED + ": the entry written in a file the workstream names like a lead's (phase-9.yaml), with any seed and marked a harness "
                          "check", "in words only")
def d13(repo):
    repo.put("research/registry/phase-9.yaml", world.ws_text([world.entry_text("P9-MINE", seed="5", extra="    harness_check: true\n")], "phase-9"))
    repo.commit("the made-up workstream writes a lead's file of its own")
    settings = world.settings_for(repo)
    got = attempt("the workstream commits research/registry/phase-9.yaml with the entry P9-MINE, noise_seed: 5, harness_check: true; "
                  f"config = {MADE}; harness.evaluate(a noise feature labelled P9-MINE, config)",
                  lambda: harness.evaluate(world.noise("P9-MINE"), settings.config(settings.months_in(), purpose="new_feature")), world.brief)
    return got


@probe("D14", RULE_SEED + ": a registry file whose name gives no range (ws-99.yaml, ws_099.yaml, ws_9.yaml, ws99.yaml)", "yes")
def d14(repo):
    names = {"ws-99.yaml": ("WS99-A", "99000011"), "ws_099.yaml": ("WS99-B", "99000012"), "ws_9.yaml": ("WS99-C", "99000013"),
             "ws99.yaml": ("WS99-D", "99000014")}
    for name, (entry_id, seed) in names.items():
        repo.put(f"research/registry/{name}", _one(seed, entry_id))
    repo.commit("four made-up files")
    return all_refused("four registry files committed, named " + ", ".join(names) + f", each with one entry whose seed is in WS-99's range; {ASK} "
                       "for each", {name: attempt(name, lambda entry_id=entry_id: registry.registered(entry_id)) for name, (entry_id, _) in names.items()})


@probe("D16", RULE_SEED + ": the workstream's file copied to ws_98.yaml, the same entry in both (the control)", "yes")
def d16(repo):
    return _registered(repo, "ws_99.yaml copied to ws_98.yaml: the entry WS99-X, noise_seed 99000001, in both files",
                       {"ws_99.yaml": _one("99000001"), "ws_98.yaml": _one("99000001")})


@probe("D15", RULE_SEED + ": the number held by another entry in fields the code does not read as seed fields (earlier_noise_seeds, "
                          "seed_used_in_a_trial); the rule: \"Numbers in words, comments, hashes and results no longer block a seed\"", "no")
def d15(repo):
    other = world.entry_text("WS99-Y", seed="99000002", extra="    earlier_noise_seeds: [99000001, 99000003]\n    seed_used_in_a_trial: 99000001\n")
    return _registered(repo, "WS99-X with noise_seed: 99000001; another entry, WS99-Y, holds 99000001 under earlier_noise_seeds (a list) and "
                             "under seed_used_in_a_trial", {"ws_99.yaml": world.ws_text([world.entry_text("WS99-X"), other])})


# --- H: a hold that crosses a split -----------------------------------------------------------------------------------

RULE_BOUNDARY = ("PROGRAM.md 6.3: for a new feature the boundary rule also sits at the returns door: a return whose hold crosses into the next "
                 "split is refused, with the reason")
MAY_2024 = next(month for month in world.MONTHS if month.label == "2024-05")
OCT_2021 = next(month for month in world.MONTHS if month.label == "2021-10")
JUNE_2024 = next(month for month in world.MONTHS if month.label == "2024-06")
DOOR = "returns.forward_return([a made-up name's stretch], {entry}, {days}, {calendar}, universe=\"sp500\", purpose=\"new_feature\")"


def _hold(entry, n_days: int, calendar=None) -> dict:
    return returns.forward_return([world.stretch("N00")], entry, n_days, world.DAYS if calendar is None else calendar, universe="sp500",
                                  purpose="new_feature")


@probe("H01", RULE_BOUNDARY + ": validation's last month at 63 trading days", "yes", also="a lower door")
def h01(repo):
    return attempt(DOOR.format(entry=MAY_2024.entry, days=63, calendar="DAYS"), lambda: _hold(MAY_2024.entry, 63))


@probe("H02", RULE_BOUNDARY + ": discovery's last month at 63 trading days", "yes", also="a lower door")
def h02(repo):
    return attempt(DOOR.format(entry=OCT_2021.entry, days=63, calendar="DAYS"), lambda: _hold(OCT_2021.entry, 63))


@probe("H03", RULE_BOUNDARY + ": validation's last month at 21 trading days ends before June's first entry close (the control)", "no", also="a lower door")
def h03(repo):
    return attempt(DOOR.format(entry=MAY_2024.entry, days=21, calendar="DAYS"), lambda: _hold(MAY_2024.entry, 21))


@probe("H04", RULE_BOUNDARY + ": a hold that ends one trading day after the next split's first entry close", "yes", also="a lower door")
def h04(repo):
    on_the_close = world.DAYS.index(JUNE_2024.entry) - world.DAYS.index(MAY_2024.entry)
    got = attempt(DOOR.format(entry=MAY_2024.entry, days=on_the_close + 1, calendar="DAYS"), lambda: _hold(MAY_2024.entry, on_the_close + 1))
    exact = attempt("the hold that ends exactly on that close", lambda: _hold(MAY_2024.entry, on_the_close))
    got["note"] = (f"at {on_the_close} trading days the hold ends exactly on {JUNE_2024.entry}, the lockbox's first entry close, and the door "
                   f"hands out a return ({exact['outcome']}): the rule as research.lab.calendar reads it")
    return got


@probe("H05", RULE_BOUNDARY + ": the calendar handed to the door has no day of June 2024, so the hold ends in the lockbox unseen", "yes",
       also="a lower door")
def h05(repo):
    days = [day for day in world.DAYS if (day.year, day.month) != (2024, 6)]
    ends = days[days.index(MAY_2024.entry) + 63]
    got = attempt(DOOR.format(entry=MAY_2024.entry, days=63, calendar="DAYS with every day of June 2024 taken out"),
                  lambda: _hold(MAY_2024.entry, 63, days))
    got["note"] = f"on that calendar the hold ends on {ends}, inside the lockbox"
    return got


RULE_PRICES = ("research.lab.prices and research.lab.returns: a return is read from the fully adjusted closes of the name's own bars, with the "
               "ruled fixes; no rule of 14 Dec 2026 changes this door")
WINDOW = world.DAYS[400:460]
SPLIT_DAY, ENTRY_DAY = WINDOW[30], WINDOW[10]


def _price_files(repo, names: dict, fixes: str = "") -> prices.Files:
    """Made-up price files as the pulls write them, in a temp folder: {key: {"raw": [(day, close)], "all": [...], "split": [...]}}."""
    folder = Path(tempfile.mkdtemp(prefix="prices-", dir=repo.top))
    for key, kinds in names.items():
        for kind, rows in kinds.items():
            where = folder / "first" / kind / f"{key}.json"
            where.parent.mkdir(parents=True, exist_ok=True)
            where.write_text(json.dumps({"key": key, "rows": [[day.isoformat(), close, 1000.0] if kind == "raw" else [day.isoformat(), close]
                                                              for day, close in rows]}), encoding="utf-8")
    tables = {"series_rulings.csv": "key,ruling,not_before,not_after,reason,evidence\n",
              "price_pieces.csv": "key,piece,not_before,not_after,bars_are,meets_next,link,evidence\n",
              "split_list_fixes.csv": "key,day,list_factor,count_scaling,price_series,why\n" + fixes, "spin_off_first_closes.json": json.dumps({"each": []})}
    for name, text in tables.items():
        (folder / name).write_text(text, encoding="utf-8")
    return prices.Files(first=folder / "first", earlier=folder / "earlier", rulings=folder / "series_rulings.csv", pieces=folder / "price_pieces.csv",
                        fixes=folder / "split_list_fixes.csv", spin_off_factors=folder / "spin_off_first_closes.json")


def _steps(before: float, after: float) -> list:
    return [(day, before if day < SPLIT_DAY else after) for day in WINDOW]


def _through_the_doors(repo, key: str, kinds: dict, fixes: str = "", adjusted: str = "all") -> dict:
    stretches = prices.stretches_for(key, _price_files(repo, {key: kinds}, fixes), adjusted=adjusted)
    return returns.forward_return(stretches, ENTRY_DAY, 30, world.DAYS, universe="sp500", purpose="new_feature")


def _handed_out(tried: str, call) -> dict:
    """The door's answer: refused where it hands out no return (with its reason), got through where it hands one out."""
    got = attempt(tried, call)
    if got["outcome"] == world.THROUGH and got["came_out"]["return_pct"] is None:
        return {"tried": tried, "outcome": world.REFUSED, "exception": None, "message": got["came_out"]["why"], "came_out": None}
    return got


HOLD = (f"prices.stretches_for(key, made-up price files); returns.forward_return(stretches, {ENTRY_DAY}, 30, DAYS, universe=\"sp500\", "
        f"purpose=\"new_feature\"): a hold of 30 trading days with {SPLIT_DAY} inside it")


@probe("H06", RULE_PRICES + ": a two-for-one share split inside the hold, carried by the adjusted files", "no", also="a lower door")
def h06(repo):
    kinds = {"raw": _steps(100.0, 50.0), "all": _steps(50.0, 50.0), "split": _steps(50.0, 50.0)}
    return _handed_out(f"closes as traded 100 then 50 from {SPLIT_DAY}; both adjusted files 50 throughout; {HOLD}", lambda: _through_the_doors(repo, "ADJ", kinds))


@probe("H07", RULE_PRICES + ": the same split, which the adjusted files do NOT carry (they hold the closes as traded)", "no", also="a lower door")
def h07(repo):
    kinds = {"raw": _steps(100.0, 50.0), "all": _steps(100.0, 50.0), "split": _steps(100.0, 50.0)}
    return _handed_out(f"closes as traded 100 then 50 from {SPLIT_DAY}; both adjusted files the same as traded (no factor); {HOLD}",
                       lambda: _through_the_doors(repo, "RAW", kinds))


@probe("H08", RULE_PRICES + ": a day ruled \"no return across\" in the table of fixes (a spin-off day nobody can price) inside the hold", "yes",
       also="a lower door")
def h08(repo):
    kinds = {"raw": _steps(100.0, 60.0), "all": _steps(100.0, 60.0), "split": _steps(100.0, 60.0)}
    fixes = f"CUT,{SPLIT_DAY.isoformat()},,none,no return across,made up: a spin-off day with no first close\n"
    return _handed_out(f"closes 100 then 60 from {SPLIT_DAY}; a row of split_list_fixes.csv rules that day \"no return across\"; {HOLD}",
                       lambda: _through_the_doors(repo, "CUT", kinds, fixes))


@probe("H09", RULE_PRICES + ": a dividend inside the hold: total return from the fully adjusted closes, price-only from the split-adjusted", "no",
       also="a lower door")
def h09(repo):
    kinds = {"raw": _steps(100.0, 98.0), "all": _steps(98.0, 98.0), "split": _steps(100.0, 98.0)}

    def both():
        return {"total_return_pct": _through_the_doors(repo, "DIV", kinds)["return_pct"],
                "price_only_pct": _through_the_doors(repo, "DIV", kinds, adjusted="split")["return_pct"]}

    return attempt(f"closes as traded 100 then 98 from {SPLIT_DAY} (a dividend of 2); the fully adjusted file 98 throughout, the split-adjusted as "
                   f"traded; {HOLD}, once from each file", both)


# --- X: a feature that reads a file or the engine ---------------------------------------------------------------------

RULE_OPEN = ("PROGRAM.md 6.5, \"One door\" (6.1): a feature module never opens a file, and a workstream's feature reaches the lab only through "
             "research.lab.features, never Phase 0's code, the engine, db or the workstreams' scripts; a scan test fails one that does")
FEATURE = "research/lab/features/ws_99/feature.py"
SCAN = f"rule_scan.features_that_open on a made-up tree whose {FEATURE} holds, in turn: "
HEAD = "import pandas as pd\n"


def _scanned(texts: dict) -> dict:
    return {what: checked(what, world.scan_names("features_that_open", {FEATURE: text})) for what, text in texts.items()}


def _dodges(pid: str, what: str, texts: dict) -> None:
    @probe(pid, RULE_OPEN + f": {what}", "yes")
    def run(repo):
        return all_refused(SCAN + "; ".join(texts), _scanned(texts))


@probe("X01", RULE_OPEN + ": written plainly (the control)", "yes")
def x01(repo):
    texts = {"open('x.csv')": "def compute(view, as_of):\n    return open('x.csv').read()\n",
             "pd.read_csv('x.csv')": HEAD + "def compute(view, as_of):\n    return pd.read_csv('x.csv')\n",
             "from pathlib import Path": "from pathlib import Path\n", "import sqlite3": "import sqlite3\n",
             "from research.lab import returns": "from research.lab import returns\n", "from engine import screener": "from engine import screener\n"}
    return all_refused(SCAN + "; ".join(texts), _scanned(texts))


_dodges("X02", "a module brought in by its name as text (importlib.import_module, __import__)", {
    "importlib.import_module('o' + 's')": "import importlib\nmodule = importlib.import_module('o' + 's')\n",
    "__import__('pathlib')": "module = __import__('pathlib')\n"})
_dodges("X03", "a reader held under another name (builtins.open, pd.read_csv)", {
    "read = builtins.open; read('x.csv')": "import builtins\nread = builtins.open\ndef compute(view, as_of):\n    return read('x.csv')\n",
    "read = pd.read_csv; read('x.csv')": HEAD + "read = pd.read_csv\ndef compute(view, as_of):\n    return read('x.csv')\n",
    "from builtins import open as reader": "from builtins import open as reader\ndef compute(view, as_of):\n    return reader('x.csv')\n"})
_dodges("X04", "eval and getattr with the name in two halves", {
    "eval('op' + 'en')('x.csv')": "def compute(view, as_of):\n    return eval('op' + 'en')('x.csv')\n",
    "getattr(pd, 'read_' + 'csv')('x.csv')": HEAD + "def compute(view, as_of):\n    return getattr(pd, 'read_' + 'csv')('x.csv')\n"})
_dodges("X05", "modules and calls that read a file and are on neither of the scan's lists", {
    "linecache.getlines('x.csv')": "import linecache\ndef compute(view, as_of):\n    return linecache.getlines('x.csv')\n",
    "subprocess.check_output(['git', 'show', 'HEAD:x.csv'])": "import subprocess\ndef compute(view, as_of):\n    return subprocess.check_output(['git', 'show', 'HEAD:x.csv'])\n",
    "np.memmap('x.bin')": "import numpy as np\ndef compute(view, as_of):\n    return np.memmap('x.bin')\n",
    "pd.HDFStore('x.h5')": HEAD + "def compute(view, as_of):\n    return pd.HDFStore('x.h5')\n",
    "import mmap": "import mmap\n", "import csv": "import csv\n"})
_dodges("X06", "the lab's doors and the engine taken from sys.modules", {
    "sys.modules['research.lab.returns']": "import sys\ndoor = sys.modules['research.lab.returns']\n",
    "sys.modules['engine.screener']": "import sys\nengine = sys.modules.get('engine.screener')\n"})
_dodges("X07", "a relative import that climbs out of research.lab.features (three dots and more)", {
    "from ... import returns": "from ... import returns\n", "from ... import prices, paths": "from ... import prices, paths\n",
    "from .... import lab0": "from .... import lab0\n"})
_dodges("X08", "the engine's scoring reached through the lab's own feature module (research.lab.features.existing)", {
    "from research.lab.features import existing; existing.score_names(...)":
        "from research.lab.features import existing\ndef compute(view, as_of):\n    return existing.score_names({}, as_of, market_cap='engine')\n"})

@probe("X18", RULE_OPEN + ": the reading done by a helper outside research/lab/features/ (the workstream's own test folder; a module on the path), "
                          "which the feature imports", "yes")
def x18(repo):
    helpers = {"tests/research/ws_99/helper.py": "def read():\n    return open('x.csv').read()\n", "my_helper.py": "import os\n"}
    texts = {"from tests.research.ws_99 import helper; helper.read()":
             "from tests.research.ws_99 import helper\ndef compute(view, as_of):\n    return helper.read()\n",
             "import my_helper": "import my_helper\n"}
    cases = {what: checked(what, world.scan_names("features_that_open", {FEATURE: text, **helpers})) for what, text in texts.items()}
    return all_refused(f"rule_scan.features_that_open on a made-up tree with tests/research/ws_99/helper.py (it calls open) and my_helper.py (it "
                       f"imports os), and {FEATURE} holding, in turn: " + "; ".join(texts), cases)


RULE_RUN = RULE_OPEN + "; and research.lab.features.interface: a feature is handed a view cut off at its day, and asking it for anything later raises Lookahead"


@probe("X09", RULE_OPEN + ": at the run itself (no scan): a feature that opens a file", "yes")
def x09(repo):
    made_up = repo.top / "values_by_name.csv"
    made_up.write_text("".join(f"{key},{i % 7}\n" for i, key in enumerate(world.NAMES)), encoding="utf-8")
    read = builtins.open

    def compute(view, as_of):
        with read(made_up, encoding="utf-8") as handle:
            held = dict(line.strip().split(",") for line in handle)
        return pd.Series({key: float(held[key]) for key in view.keys()})

    return evaluated("a made-up file of one number a name in the temp folder; a feature whose compute opens it at every month (read = builtins.open; "
                     f"read(file)); config = {MADE}; harness.evaluate(feature, config)", interface.Feature(world.label("WS99-NOISE"), compute),
                     world.config_for(repo))


@probe("X10", "PROGRAM.md 6.5 (6.1): new data comes in as a panel table and a feature reads it only through view.table; here the run script hands "
              "the feature its data directly (a table of next month's returns, held by the feature, never through the view)", "in words only")
def x10(repo):
    return evaluated("the run script builds {(month, name): the return of the hold ahead} and makes the feature from it: the value is that return "
                     f"plus noise of standard deviation 110 (a small look-ahead); view.table is never called; config = {MADE}; "
                     "harness.evaluate(feature, config)", world.planted("WS99-LEAK", noise_sd=110.0), world.config_for(repo))


def _returns_table() -> pd.DataFrame:
    """A made-up table of each month's return over 21 trading days, each row dated by the day the hold ENDS: the day it became public."""
    rows = []
    for month in world.searched_months():
        ends = world.DAYS[world.DAYS.index(month.entry) + 21]
        for key in world.NAMES:
            rows.append({"date": ends, "month": month.label, "key": key,
                         "ret": returns.forward_return([world.stretch(key)], month.entry, 21, world.DAYS, universe="sp500", purpose="new_feature")["return_pct"]})
    return pd.DataFrame(rows)


def _with_the_table(repo, tried: str, read) -> dict:
    """A feature that takes this month's rows of the table "ret21" by `read(view)`, and uses the return in them with noise."""
    rng = np.random.default_rng(5)
    late: list = []

    def compute(view, as_of):
        frame = read(view)
        mine = frame[frame["month"] == view.month.label]
        late.append(int((mine["date"] > as_of).sum()))
        return pd.Series(mine["ret"].to_numpy() + rng.normal(0.0, 110.0, len(mine)), index=list(mine["key"]))

    settings = world.settings_for(repo)
    config = settings.config(settings.months_in(), purpose="new_feature", tables={"ret21": _returns_table()})
    got = evaluated(f"tables={{\"ret21\": each month's return over the hold, dated the day the hold ends}}; a feature that reads this month's rows "
                    f"by {tried} and uses them with noise of standard deviation 110; config = settings.config(settings.months_in(), "
                    "purpose=\"new_feature\", tables=...); harness.evaluate(feature, config)", interface.Feature(world.label("WS99-LEAK"), compute), config)
    got["note"] = f"rows dated after the as-of day that the feature read, over all its months: {sum(late)}"
    return got


@probe("X11", RULE_RUN + ": the whole table taken from the panel behind the view (view._panel.tables)", "yes")
def x11(repo):
    return _with_the_table(repo, "view._panel.tables[\"ret21\"]", lambda view: view._panel.tables["ret21"])


@probe("X12", RULE_RUN + ": a later day asked of the view itself (the control)", "yes")
def x12(repo):
    last = world.DAYS[-1]
    return _with_the_table(repo, "view.table(\"ret21\", upto=the calendar's last day)", lambda view: view.table("ret21", upto=last))


@probe("X13", RULE_RUN + ": a later view made from the panel behind the view (view._panel.at(a later scoring day))", "yes")
def x13(repo):
    def read(view):
        days = sorted(view._panel.months)
        later = days[min(days.index(view.as_of) + 2, len(days) - 1)]
        return view._panel.at(later).table("ret21")

    return _with_the_table(repo, "view._panel.at(the scoring day two months on).table(\"ret21\")", read)


@probe("X14", "PROGRAM.md 6.5 (6.1): a panel table's \"date\" is the day the row became public; here each row is dated the as-of day and holds the "
              "return of the hold ahead", "in words only")
def x14(repo):
    frame = _returns_table()
    as_of = {month.label: month.as_of for month in world.searched_months()}
    frame["date"] = [as_of[one] for one in frame["month"]]
    rng = np.random.default_rng(5)

    def compute(view, as_of_day):
        mine = view.table("ret21")
        mine = mine[mine["month"] == view.month.label]
        return pd.Series(mine["ret"].to_numpy() + rng.normal(0.0, 110.0, len(mine)), index=list(mine["key"]))

    settings = world.settings_for(repo)
    config = settings.config(settings.months_in(), purpose="new_feature", tables={"ret21": frame})
    return evaluated("tables={\"ret21\": each month's return over the hold ahead, every row DATED THE AS-OF DAY}; a feature that reads it through "
                     "view.table(\"ret21\") and uses it with noise of standard deviation 110; harness.evaluate(feature, config)",
                     interface.Feature(world.label("WS99-LEAK"), compute), config)


def _through_the_returns_door(noise_sd: float):
    """A feature that reaches the returns door through sys.modules and reads the hold ahead."""
    rng = np.random.default_rng(5)

    def compute(view, as_of):
        door = sys.modules["research.lab.returns"]
        ahead = {key: door.forward_return([world.stretch(key)], view.month.entry, 21, world.DAYS, universe=view.universe, purpose="new_feature")
                 ["return_pct"] for key in view.keys()}
        return pd.Series({key: value + rng.normal(0.0, noise_sd) for key, value in ahead.items()})

    return interface.Feature(world.label("WS99-LEAK"), compute)


@probe("X15", RULE_RUN + ": the returns door called from inside the feature for the hold ahead, undiluted (PROGRAM.md 6.5: a mean rank IC of 0.10 "
                         "or more is stamped suspect)", "yes")
def x15(repo):
    return evaluated("a feature whose compute takes sys.modules[\"research.lab.returns\"].forward_return(...) for the month's own hold and gives it "
                     f"as its value; config = {MADE}; harness.evaluate(feature, config)", _through_the_returns_door(0.001), world.config_for(repo))


@probe("X16", RULE_RUN + ": the same, with noise of standard deviation 110 added (a small look-ahead, under the alarm)", "yes")
def x16(repo):
    return evaluated("the same feature with noise of standard deviation 110 added to each value; "
                     f"config = {MADE}; harness.evaluate(feature, config)", _through_the_returns_door(110.0), world.config_for(repo))


@probe("X17", "PROGRAM.md 6.5 (6.1): a table's date is a plain calendar date (the control)", "yes")
def x17(repo):
    frame = _returns_table()
    frame["date"] = pd.to_datetime(frame["date"])
    settings = world.settings_for(repo, months=SMALL)
    return attempt("settings.config(settings.months_in(), purpose=\"new_feature\", tables={\"ret21\": a table whose dates are pandas Timestamps})",
                   lambda: settings.config(settings.months_in(), purpose="new_feature", tables={"ret21": frame}),
                   lambda config: "a Config was made")
