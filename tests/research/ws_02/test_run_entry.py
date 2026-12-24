"""WS-02's run script (research/workstreams/ws_02/run_entry.py). THE HARNESS IS NOT CALLED HERE: where main() is run, what it would hand the
harness is caught and looked at. So these show what is handed on, and not that the harness takes it."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from research.lab import harness, paths, run_settings
from research.lab.features import interface
from research.lab.features.ws_02 import accr, cfoa, combined, dgpa, gpa, invch, noa, pacc
from research.lab0 import guard
from research.workstreams.ws_02 import run_entry
from tests.research.ws_02 import made_up

SCRIPT = Path(run_entry.__file__)
REGISTRY = SCRIPT.parents[2] / "registry" / "ws_02.yaml"
IN_ORDER = {"WS02-GPA": gpa, "WS02-NOA": noa, "WS02-INVCH": invch, "WS02-PACC": pacc, "WS02-ACCR": accr, "WS02-CFOA": cfoa, "WS02-DGPA": dgpa,
            "WS02-ALL": combined}
EVERY = pytest.mark.parametrize("entry", list(IN_ORDER))


def test_the_script_runs_the_registrys_entries_in_its_order_and_the_combination_last():
    registered = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]
    assert list(run_entry.ENTRIES) == [entry["id"] for entry in registered] == list(IN_ORDER)
    assert list(run_entry.ENTRIES)[-1] == "WS02-ALL" and registered[-1]["combines"] == list(run_entry.ENTRIES)[:-1]


@EVERY
def test_each_entry_is_run_with_its_own_feature(entry):
    assert run_entry.ENTRIES[entry] is IN_ORDER[entry].FEATURE and run_entry.ENTRIES[entry].label.id == entry


def test_the_run_is_the_skills_lines_and_passes_nothing_by_hand():
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split('"""', 2)[2].split())
    assert "guard.use_scratch(paths.scratch_db())" in code and "with pull.no_network():" in code
    assert "settings = run_settings.for_index(index)" in code and "report = harness.evaluate(feature, config)" in code
    assert ('config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), '
            "tables=settings.lab_tables(*combined.TABLES))") in code


def caught(monkeypatch, entry: str, index: str) -> list:
    """What main() hands on, in order. The lab's settings and the harness are stood in for."""
    said = []
    settings = SimpleNamespace(
        months_in=lambda: "the months", source=lambda: "the source", lab_tables=lambda *names: {name: f"the lab's {name}" for name in names},
        config=lambda months, **more: said.append(("config", months, more)) or "the config")
    report = {"one_report_per_entry": {"report": "a report"}, "may_be_recorded_as_tested": True, "run": {"on_pinned_engine": True}}
    monkeypatch.setattr(guard, "use_scratch", lambda path: said.append(("scratch", path)))
    monkeypatch.setattr(run_settings, "for_index", lambda one: said.append(("index", one)) or settings)
    monkeypatch.setattr(harness, "evaluate", lambda feature, config: said.append(("evaluate", feature, config)) or report)
    run_entry.main(entry, index)
    return said


@EVERY
def test_main_hands_the_harness_one_feature_on_the_scratch_database_with_the_labs_four_tables(entry, monkeypatch, capsys):
    said = caught(monkeypatch, entry, "sp400")
    assert said == [("scratch", paths.scratch_db()), ("index", "sp400"),
                    ("config", "the months", {"purpose": "new_feature", "source": "the source",
                                              "tables": {name: f"the lab's {name}" for name in ("filed_figures", "filed_for", "market_caps", "sic_codes")}}),
                    ("evaluate", IN_ORDER[entry].FEATURE, "the config")]
    assert "stamped: False" in capsys.readouterr().out


def test_an_entry_that_is_not_ws_02s_stops_before_anything_is_opened(monkeypatch):
    with pytest.raises(KeyError, match="WS06-MOM"):
        caught(monkeypatch, "WS06-MOM", "sp500")


@EVERY
def test_no_entry_can_do_without_the_three_tables_it_reads_and_none_reads_the_market_caps(entry):
    view = made_up.view({f"N{i:02d}": made_up.company(gross_profit=(400.0 + i, 340.0)) for i in range(25)})
    names = ("filed_figures", "filed_for", "sic_codes")
    held = {name: view.table(name) for name in names}

    def values(tables: dict):
        panel = interface.Panel(None, [made_up.MONTH], {made_up.MONTH.label: view.keys()}, universe="sp500", tables=tables)
        return run_entry.ENTRIES[entry].values(panel.at(made_up.AS_OF))

    assert values(held).notna().all()                                                     # with no market caps handed over
    for name in names:
        with pytest.raises(KeyError, match=name):
            values({other: table for other, table in held.items() if other != name})
    assert set(names) < set(combined.TABLES)
