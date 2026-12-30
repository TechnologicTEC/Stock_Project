"""WS-18's three run scripts (rdm_run.py, ocfp_run.py, all_run.py), one for each entry. THE HARNESS IS NOT CALLED HERE: where main() is run, what it would hand the harness is caught and looked at. So
these show what is handed on, and not that the harness takes it. Made-up filings only."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from research.lab import harness, paths, registry, run_settings
from research.lab.features import interface
from research.lab.features.ws_18 import combined, ocfp, rdm
from research.lab0 import guard
from research.workstreams.ws_18 import all_run, ocfp_run, rdm_run
from tests.research.ws_18.made_up import AS_OF, CASH, MONTHS, RESEARCH, panel, year

SCRIPTS = {"WS18-RDM": (rdm_run, rdm), "WS18-OCFP": (ocfp_run, ocfp), "WS18-ALL": (all_run, combined)}
EVERY = pytest.mark.parametrize("entry", list(SCRIPTS))
ASKED = ("filed_figures", "filed_for", "market_caps", "sic_codes")


def code(script) -> str:
    return " ".join(Path(script.__file__).read_text(encoding="utf-8").split('"""', 2)[2].split())


def test_there_is_one_script_for_each_registered_entry():
    registered = [entry["id"] for entry in yaml.safe_load((registry.FOLDER / "ws_18.yaml").read_text(encoding="utf-8"))["questions"]]
    assert registered == list(SCRIPTS)
    assert {path.name for path in Path(rdm_run.__file__).parent.glob("*_run.py")} == {"rdm_run.py", "ocfp_run.py", "all_run.py"}


@EVERY
def test_the_run_is_the_skills_lines_and_passes_nothing_by_hand(entry):
    text, module = code(SCRIPTS[entry][0]), SCRIPTS[entry][1].__name__.rsplit(".", 1)[1]
    assert "guard.use_scratch(paths.scratch_db())" in text and "with pull.no_network(): main(*sys.argv[1:])" in text
    assert "settings = run_settings.for_index(index)" in text and f"report = harness.evaluate({module}.FEATURE, config)" in text
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), tables=settings.lab_tables(*combined.TABLES))' in text


def caught(monkeypatch, script, index: str) -> list:
    """What main() hands on, in order. The lab's settings and the harness are stood in for."""
    said = []
    settings = SimpleNamespace(months_in=lambda: "the months", source=lambda: "the source", lab_tables=lambda *names: {name: f"the lab's {name}" for name in names},
                               config=lambda months, **more: said.append(("config", months, more)) or "the config")
    report = {"one_report_per_entry": {"report": "a report"}, "may_be_recorded_as_tested": True, "run": {"on_pinned_engine": True}}
    monkeypatch.setattr(guard, "use_scratch", lambda path: said.append(("scratch", path)))
    monkeypatch.setattr(run_settings, "for_index", lambda one: said.append(("index", one)) or settings)
    monkeypatch.setattr(harness, "evaluate", lambda feature, config: said.append(("evaluate", feature, config)) or report)
    script.main(index)
    return said


@EVERY
@pytest.mark.parametrize("index", ["sp500", "sp400"])
def test_main_hands_the_harness_its_own_feature_on_the_scratch_database_with_the_labs_four_tables(entry, index, monkeypatch, capsys):
    script, module = SCRIPTS[entry]
    assert module.FEATURE.label.id == entry
    assert caught(monkeypatch, script, index) == [
        ("scratch", paths.scratch_db()), ("index", index),
        ("config", "the months", {"purpose": "new_feature", "source": "the source", "tables": {name: f"the lab's {name}" for name in ASKED}}),
        ("evaluate", module.FEATURE, "the config")]
    assert "stamped: False" in capsys.readouterr().out


@EVERY
def test_no_entry_can_do_without_one_of_the_tables_it_is_run_with(entry):
    companies = {f"N{n:02d}": {CASH: [year(10.0 + n)], RESEARCH: [year(90.0 - n)]} for n in range(25)}
    whole = panel(companies).at(AS_OF)
    held = {name: whole.table(name) for name in ASKED}

    def values(tables: dict):
        return SCRIPTS[entry][1].FEATURE.values(interface.Panel(None, MONTHS, {month.label: list(companies) for month in MONTHS}, universe="sp500", tables=tables).at(AS_OF))

    assert values(held).notna().all()
    for name in ASKED:
        with pytest.raises(KeyError, match=name):
            values({other: table for other, table in held.items() if other != name})
