"""P1-KNOWN-NULL-4 (the owner, 22 Dec 2026, his condition on Gate 1): its feature, by step 4 of the evaluate-factor skill, and its
run script, by steps 5 and 6. Made-up months and names: nothing here reads a price or a return."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import yaml

from research.lab import calendar, registry
from research.lab.features import interface
from research.lab.features.phase_1 import known_null_4

SCRIPT = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "known_null_4_run.py"
FIRST, LATER = calendar.Month("2020-03", date(2020, 2, 28), date(2020, 3, 2)), calendar.Month("2020-04", date(2020, 3, 31), date(2020, 4, 1))
feature = known_null_4.FEATURE


def _panel(source=None) -> interface.Panel:
    rows = {"date": [date(2020, 2, 3), date(2020, 3, 2)], "key": ["AAA", "AAA"], "x": [1.0, 9.0]}      # the second: after the as-of day
    names = [f"N{i:03d}" for i in range(300)]
    return interface.Panel(source, [FIRST, LATER], {"2020-03": ["AAA", *names], "2020-04": ["BBB", "AAA"]}, universe="sp500",
                           tables={"mine": pd.DataFrame(rows)})


def _entry() -> dict:
    blocks = yaml.safe_load((registry.FOLDER / "phase-1.yaml").read_text(encoding="utf-8"))
    return next(entry for entry in blocks["harness_checks_added_22_dec_2026"] if entry["id"] == "P1-KNOWN-NULL-4")


def test_every_name_of_the_month_has_one_number_and_keeps_it():
    panel = _panel()
    first, later = feature.values(panel.at(FIRST.as_of)), feature.values(panel.at(LATER.as_of))

    assert list(first.index) == panel.members["2020-03"] and first.notna().all() and first.nunique() == 301
    assert set(later.index) == {"AAA", "BBB"} and later["AAA"] == first["AAA"]


def test_the_numbers_are_noise_of_its_own_seed(monkeypatch):
    first = feature.values(_panel().at(FIRST.as_of))
    assert abs(first.mean()) < 0.25 and 0.85 < first.std() < 1.15                   # standard normal, 301 names

    monkeypatch.setattr(known_null_4, "FEATURE_SEED", 1)
    assert (feature.values(_panel().at(FIRST.as_of)) != first).all()


def test_its_label_and_its_seed_are_the_entrys():
    entry, label = _entry(), feature.label

    assert (label.id, label.expected_sign, label.workstream) == (entry["id"], entry["predicted_sign"], "phase-1")
    assert label.inputs == ("the month's names",) and known_null_4.FEATURE_SEED == entry["feature_seed"]
    assert entry["harness_check"] is True and entry["tier"] == "A"


def test_the_run_is_the_skills_lines_and_passes_nothing_by_hand():
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split('"""', 2)[2].split())

    assert "settings = run_settings.for_index(index)" in code and "report = harness.evaluate(known_null_4.FEATURE, config)" in code
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())' in code
    assert "guard.use_scratch(paths.scratch_db())" in code and "with pull.no_network():" in code
    assert "harness.write" not in code and "write_new" not in code                  # evaluate writes the run's files itself
