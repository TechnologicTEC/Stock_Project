"""
Faults planted one at a time in WS-18's features, in memory, to see whether the workstream's own tests of them fail.

WHY. The question is whether a row of the design's tables is held by no test, or whether a test could not fail. The
workstream planted eight faults and did not keep its script. Here each fault is a row of the design's Sections 2, 4 and 5
done wrong. It is put in place in a process of its own, before the features are imported, and that process runs
tests/research/ws_18/test_the_two.py and test_combined.py. A fault that no test fails on is named. No file is changed:
the fault lives in that process's memory and ends with it. No lab table is opened and no return is read.

    (from the working copy's top) python -m research.reviews.ws_18.planted_faults            every fault, and a run with none
    python -m research.reviews.ws_18.planted_faults <fault>                                  one fault: the tests' own output
"""
from __future__ import annotations

import re
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from research.reviews.ws_18 import own_values as own

TESTS = ("tests/research/ws_18/test_the_two.py", "tests/research/ws_18/test_combined.py")
RDM, OCFP = own.RDM, own.OCFP


def _caps(newest: bool):
    def market_caps(view):
        table = view.table("market_caps").sort_values("date", kind="mergesort").drop_duplicates("key", keep="last" if newest else "first")
        return table.set_index("key")["market_cap"].astype(float).reindex(view.keys())
    return [("research.lab.features.filed", "market_caps", lambda original: market_caps)]


def _codes_of_any_day():
    def sic_codes(view):
        codes = view.table("sic_codes").sort_values("date", kind="mergesort").drop_duplicates("key", keep="last")
        return pd.Series(codes["sic"].astype(int).to_numpy(), index=codes["key"].to_numpy(), dtype=float).reindex(view.keys())
    return [("research.lab.features.ws_18.parts", "sic_codes", lambda original: sic_codes)]


def _no_code_dropped():
    return [("research.lab.features.ws_18.parts", "sic_codes", lambda original: lambda view: original(view).fillna(6798.0))]


def _figures(change):
    def wrap(original):
        def figures(view, item, **more):
            return change(view, item, original(view, item, **more))
        return figures
    return [("research.lab.features.filed", "figures", wrap)]


def _zero_for_a_blank(view, item, got):
    got.loc[got["value"].isna() & got["may_be_zero"], "value"] = 0.0
    return got


def _second_tag_for_a_blank(view, item, got):
    table, whose = view.table("filed_figures"), view.table("filed_for")
    table = table[(table["item"] == item).to_numpy()]
    company = {key: filings for day, key, filings in zip(whose["date"], whose["key"], whose["filings"]) if day == view.as_of}
    for key in got.index[got["value"].isna()]:
        rows = table[(table["filings"] == company.get(key)).to_numpy()]
        found = own.figure_on(list(zip(rows["date"], rows["tag"], rows["period_end"], rows["kind"], rows["value"])), own.TAGS[item][1:], view.as_of)
        if found.state == "value":
            got.at[key, "value"] = found.value
    return got


def _older():
    return [("research.lab.features.filed", "_figures", lambda original: lambda view, item, max_age: original(view, item, max_age + 1))]


def _entry(entry: str, *, left_out=None, keep="as it is"):
    def wrap(original):
        def feature(entry_id, item, literature_ref, *, left_out: tuple, keep=None):
            if entry_id == entry:
                left_out, keep = given_left_out or left_out, keep if given_keep == "as it is" else given_keep
            return original(entry_id, item, literature_ref, left_out=left_out, keep=keep)
        return feature
    given_left_out, given_keep = left_out, keep
    return [("research.lab.features.ws_18.parts", "feature", wrap)]


FAULTS = {
    "the newest market cap up to the day, where the day has none": lambda: _caps(True),
    "the first market cap in the table, not the day's": lambda: _caps(False),
    "the newest SIC code up to the day, where the day has none": _codes_of_any_day,
    "a name with no SIC code has no value": _no_code_dropped,
    "a blank is read as zero where the lab says it may be": lambda: _figures(_zero_for_a_blank),
    "a blank, or a figure the lab blanks, is filled by the second tag": lambda: _figures(_second_tag_for_a_blank),
    "a figure 201 days old is used": _older,
    "research spending below zero is kept": lambda: _entry(RDM, keep=None),
    "a filed zero of research spending is blank": lambda: _entry(RDM, keep=lambda amount: amount > 0),
    "a negative cash flow is blank": lambda: _entry(OCFP, keep=lambda amount: amount >= 0),
    "SIC code 6999 has a cash flow value": lambda: _entry(OCFP, left_out=(6000, 6998)),
    "SIC code 6000 has a cash flow value": lambda: _entry(OCFP, left_out=(6001, 6999)),
    "only property trusts have no cash flow value": lambda: _entry(OCFP, left_out=(6798, 6798)),
    "property trusts have a research value": lambda: _entry(RDM, left_out=(6799, 6798)),
    "banks and insurers have no research value": lambda: _entry(RDM, left_out=(6000, 6999)),
}


@contextmanager
def planted(name: str):
    """One fault in place: each (module, name) it changes is put back afterwards."""
    import importlib

    done = []
    try:
        for module_name, attribute, make in FAULTS[name]():
            module = importlib.import_module(module_name)
            original = getattr(module, attribute)
            setattr(module, attribute, make(original))
            done.append((module, attribute, original))
        yield [(module.__name__, attribute) for module, attribute, _ in done]
    finally:
        for module, attribute, original in reversed(done):
            setattr(module, attribute, original)


def said(output: str) -> dict:
    """What a run of the tests said: how many failed and passed, and which failed."""
    last = [line for line in output.splitlines() if re.search(r"\d+ (passed|failed|error)", line)]
    counts = {word: int(number) for number, word in re.findall(r"(\d+) (passed|failed|error)", last[-1])} if last else {}
    names = sorted({line.split("::", 1)[1].split(" ")[0].split("[")[0] for line in output.splitlines() if line.startswith(("FAILED", "ERROR")) and "::" in line})
    return {"failed": counts.get("failed", 0) + counts.get("error", 0), "passed": counts.get("passed", 0), "tests_that_failed": names, "read": bool(last)}


def main(name: str | None = None) -> None:
    if name is not None:
        import pytest

        if name == "none":
            raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", *TESTS]))
        with planted(name):
            raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", *TESTS]))
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    each = {}
    for fault in ("none", *FAULTS):
        run = subprocess.run([sys.executable, "-m", "research.reviews.ws_18.planted_faults", fault], capture_output=True, text=True, cwd=Path(__file__).resolve().parents[3])
        each[fault] = said(run.stdout)
        print(f"{each[fault]['failed']:3d} failed, {each[fault]['passed']:3d} passed | {fault}")
    unseen = [fault for fault, one in each.items() if fault != "none" and one["failed"] == 0]
    got = {"what": "faults planted one at a time, in memory, in WS-18's features, and what its own tests said of each; no lab table is opened and no return is read",
           "tests": list(TESTS), "with_no_fault": each.pop("none"), "faults": len(each), "faults_no_test_failed_on": unseen, "each": each}
    results.write_new(Path(__file__).resolve().parent / "results" / "planted_faults.json", got)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
