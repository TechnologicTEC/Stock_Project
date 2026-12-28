"""Does every member month keep its sector now that the lab reads its own copy of the two stock lists, and what would the site's new lists have changed? (Project
decision, 27 Dec 2026.) Written and committed before it is run. The sector here is the one a name is scored on (research.lab.profiles): the engine's bucket, with the
industry's words, the company's name and the part of the rule that gave them. The universe table's own sector comes from a fixed table of codes and reads no list.

THREE RUNS OF THE RULE, each by that commit's own code, taken whole out of git into a folder that is thrown away, on the same data:
  before      cbb3b65, when the lab read the site's lists and they were those of 17 Nov 2026
  the lab's   this commit, on the lab's own copy
  the site's  a28d74a, when the lab still read the site's lists and they had been refreshed on 26 Dec 2026

THE RULE, before the run. For every name in the lab's universe table of either index (the file its record names, by its hash), over every month it holds:
  1. PASSES when no member month differs in any of the four between "before" and "the lab's". If one does, stop: nothing goes on.
  2. No pass mark: every name that differs between "before" and "the site's", with its months, both sectors and the votes that moved it. Expected: Granite (GVA) alone,
     48 months of 2016 to 2019. Anything else is named.
  3. No pass mark: the names scored in the control table (held to its record's hash), and how many have there the sector "the lab's" gives.

No return, no score, no call: it all runs inside research.lab.pull.no_network().

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.stock_lists_sectors
"""
from __future__ import annotations

from pathlib import Path

RESULT = Path(__file__).resolve().parent / "results" / "stock_lists_sectors.json"
REPO = Path(__file__).resolve().parents[3]
BEFORE, THE_SITES = "cbb3b65", "a28d74a"
PARTS = ("sector", "industry", "name", "given_by")
TAKEN = ("db", "engine", "research/__init__.py", "research/lab", "research/lab0", "research/workstreams/ws-00/past_members.csv", "research/workstreams/phase-1/new_members.csv")
# Run in the folder a commit was taken out to: the rule as that commit has it, asked for every key.
ASK = """
import json, sys
from collections import Counter
from research.lab import profiles, pull
with pull.no_network():
    rule = profiles.lab_rule()
    names, codes = {}, {}
    for key in json.load(open(sys.argv[1], encoding="utf-8")):
        got = rule(key, None)
        names[key] = [*(got or (None, None, None)), rule.source[key]]
        row = rule.past.get(key) or rule.new.get(key)
        if rule.source[key] == profiles.FALLBACK:
            codes[key] = str(rule.filing_index(row["cik"]).get("sic") or "")
votes = {}
for code, sector in rule.known:
    votes.setdefault(code, Counter())[sector] += 1
json.dump({"names": names, "codes": codes, "votes": votes, "listed": len(rule.known)}, open(sys.argv[2], "w", encoding="utf-8"))
"""


def compared(one: dict, other: dict, months: dict[str, list[str]]) -> dict:
    """How two runs of the rule differ over the member months of one index. months: {key: its months, in order}."""
    changed = []
    for key in sorted(months):
        was, now = one["names"][key], other["names"][key]
        if was != now:
            code = one["codes"].get(key) or other["codes"].get(key)
            changed.append({"key": key, "member_months": len(months[key]), "first": months[key][0], "last": months[key][-1],
                            "what_differs": [part for part, a, b in zip(PARTS, was, now) if a != b], "was": dict(zip(PARTS, was)), "would_be": dict(zip(PARTS, now)),
                            "code": code, "votes_were": one["votes"].get(code, {}), "votes_would_be": other["votes"].get(code, {})})
    return {"names": len(months), "member_months": sum(len(some) for some in months.values()), "names_that_differ": len(changed),
            "member_months_that_differ": sum(row["member_months"] for row in changed),
            "member_months_with_another_sector": sum(row["member_months"] for row in changed if "sector" in row["what_differs"]), "changed": changed}


def beside_the_control_table(run: dict, scored: dict[str, list[str]]) -> dict:
    """scored: {key: the sectors the control table was scored on for it}."""
    other = {key: {"in_the_control_table": found, "now": run["names"][key][0]} for key, found in sorted(scored.items()) if found != [run["names"][key][0]]}
    return {"names_scored": len(scored), "the_same_sector": len(scored) - len(other), "another": other}


def taken_out(commit: str, folder: Path) -> Path:
    """The commit's own code, taken out of git into a folder of its own."""
    import io
    import subprocess
    import tarfile

    body = subprocess.run(["git", "archive", commit, *TAKEN], cwd=REPO, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(body)) as packed:
        packed.extractall(folder, filter="data")
    return folder


def main() -> int:
    import hashlib
    import json
    import subprocess
    import sys
    import tempfile

    import pandas as pd

    from research.lab import controls, engine_pin, feature_tables, paths, pull, results, working_copy
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    guard.use_scratch(paths.scratch_db())                     # the runs below inherit it

    def held(path: Path, sha256: str) -> dict:
        found = hashlib.sha256(paths.must_exist(path).read_bytes()).hexdigest()
        if found != sha256:
            raise SystemExit(f"STOP: {path.name} is not the file its record names. Nothing was compared.")
        return {"file": path.name, "sha256": found}

    record = json.loads(feature_tables.RESULT.read_text(encoding="utf-8"))[feature_tables.SIC_CODES]
    tables, months = {}, {}
    for index in ("sp500", "sp400"):
        path = paths.panels("phase1", f"universe_{index}.parquet")
        tables[index] = held(path, record[index]["sha256"])
        frame = pd.read_parquet(path, columns=["month", "ticker"])
        months[index] = {key: sorted(some) for key, some in frame.groupby("ticker")["month"]}
    of_the_controls = json.loads(controls.RESULT.read_text(encoding="utf-8"))["table"]
    tables["control_table"] = held(controls.table_path(), of_the_controls["sha256"])

    with pull.no_network(), tempfile.TemporaryDirectory() as made:
        keys = Path(made) / "keys.json"
        keys.write_text(json.dumps(sorted(set(months["sp500"]) | set(months["sp400"]))), encoding="utf-8")
        started = {}
        for name, at in (("before", BEFORE), ("the_labs", commit), ("the_sites", THE_SITES)):
            folder = taken_out(at, Path(made) / name)
            started[name] = subprocess.Popen([sys.executable, "-c", ASK, str(keys), str(folder / "out.json")], cwd=folder, stderr=subprocess.PIPE, text=True)
        for name, one in started.items():
            _, said = one.communicate()
            if one.returncode:
                raise SystemExit(f"STOP: the run of {name} failed: {said[-1500:]}")
        runs = {name: json.loads((Path(made) / name / "out.json").read_text(encoding="utf-8")) for name in started}

    table = pd.read_parquet(controls.table_path(), columns=["universe", "key", "status", "sector_bucket"])
    out = {"rule": __doc__, "run": engine_pin.stamp(), "commits": {"before": BEFORE, "the_labs": commit, "the_sites": THE_SITES}, "tables": tables,
           "names_with_a_vote": {name: run["listed"] for name, run in runs.items()}, "indexes": {}}
    for index in months:
        scored = table[(table["universe"] == index) & (table["status"] == "scored")].groupby("key")["sector_bucket"].agg(lambda found: sorted(set(found))).to_dict()
        out["indexes"][index] = {"1_before_and_the_labs": compared(runs["before"], runs["the_labs"], months[index]),
                                 "2_before_and_the_sites": compared(runs["before"], runs["the_sites"], months[index]),
                                 "3_beside_the_control_table": beside_the_control_table(runs["the_labs"], scored)}
    out["passes"] = all(got["1_before_and_the_labs"]["names_that_differ"] == 0 for got in out["indexes"].values())
    guard.assert_scratch(paths.scratch_db())
    print("wrote", results.write_new(RESULT, out).name, "| passes:", out["passes"], "| names with a vote:", out["names_with_a_vote"])
    for index, got in out["indexes"].items():
        for part in ("1_before_and_the_labs", "2_before_and_the_sites"):
            print(index, part, {name: value for name, value in got[part].items() if name != "changed"})
            for row in got[part]["changed"]:
                print("   ", row["key"], row["member_months"], "months", row["first"], "to", row["last"], "|", row["was"]["sector"], "->", row["would_be"]["sector"], "| code", row["code"],
                      row["votes_were"], "->", row["votes_would_be"], "| differs in", row["what_differs"])
        beside = got["3_beside_the_control_table"]
        print(index, "control table: scored", beside["names_scored"], "the same", beside["the_same_sector"], "another", list(beside["another"])[:10])
    return 0 if out["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
