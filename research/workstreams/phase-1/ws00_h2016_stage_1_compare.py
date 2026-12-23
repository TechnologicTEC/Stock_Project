"""WS00-H2016: IS STAGE 1'S SECOND RESULT THE SAME AS ITS FIRST? The rule that
decides whether stage 2 is started. Written and committed before stage 1 is
run again.

WHY. Stage 1 was run on 10 Dec 2026 from commit 1c8cc0b. Stage 2 then stopped
with an error before any result (a fault in the run script, not in a figure),
so by the owner's word the fix meant a new commit and stage 1 again. The owner, that
night: "if stage 1's figures equal _run1's exactly and the two-process smoke
passed, my go stands for stage 2 ... If anything differs, STOP and bring it
to me."

THE RULE (registry ws-00.yaml, WS00-H2016,
the_fix_and_the_conditional_go_10_dec_night, c; the lead's reading of "equal
exactly", recorded before stage 1 was run again).
  THE FIRST   results/ws00_h2016_gates_run1.json and its two scores files,
              kept as panels/phase1/ws00_h2016_scores_<index>_run1.parquet
  THE SECOND  results/ws00_h2016_gates.json and
              panels/phase1/ws00_h2016_scores_<index>.parquet
  1. Every value of the second gates file equals the first's, place for
     place, over the WHOLE file, with no tolerance (research.lab.h2016.
     same_but_for). NOT COMPARED, and listed: the four values that name a run
     and not what it found: commit, tag, minutes and run.repo_commit. A place
     only one file has is a difference.
  2. So every figure of both indexes, every table's hash, the list of
     corrections, the engine's tree and the names the lab could not load must
     be the same, and so must each scores file's rows and hash, which the
     gates file holds.
  3. Each of the four scores files on disk is hashed, and each must be the
     file its own gates file names. So the two scores files of an index are
     the same BYTE FOR BYTE. A scores file whose bytes differ is a
     difference, whatever its cells hold.
"THE SAME" means no difference under 1 and every hash of 3 as expected.
Anything else: STOP. Stage 2 is not started, and it goes to the owner.

No cell of a scores file is read: the files are hashed. No price and no
return is read. No call: the whole run is inside
research.lab.pull.no_network(). The result file is never written over.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/ws00_h2016_stage_1_compare.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import hashlib  # noqa: E402
import json  # noqa: E402

from research.lab import h2016, results  # noqa: E402

HERE = Path(__file__).resolve().parent
FIRST = HERE / "results" / "ws00_h2016_gates_run1.json"
SECOND = HERE / "results" / "ws00_h2016_gates.json"
OUT = HERE / "results" / "ws00_h2016_stage_1_compare.json"
INDEXES = ("sp500", "sp400")
NAMES_THE_RUN = ("commit", "tag", "minutes", "run.repo_commit")      # what names a run and not what it found; nothing else is left out


def scores_file(index: str, *, first: bool) -> Path:
    return paths.panels("phase1", f"ws00_h2016_scores_{index}{'_run1' if first else ''}.parquet")


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main() -> int:
    first = json.loads(paths.must_exist(FIRST).read_text(encoding="utf-8"))
    second = json.loads(paths.must_exist(SECOND).read_text(encoding="utf-8"))
    found = h2016.same_but_for(first, second, NAMES_THE_RUN)
    scores = {}
    for index in INDEXES:
        on_disk_first, on_disk_second = file_hash(paths.must_exist(scores_file(index, first=True))), file_hash(paths.must_exist(scores_file(index, first=False)))
        said_first, said_second = first["scores_files"][index]["sha256"], second["scores_files"][index]["sha256"]
        scores[index] = {"the_first_file_is_the_one_its_gates_file_names": on_disk_first == said_first,
                         "the_second_file_is_the_one_its_gates_file_names": on_disk_second == said_second,
                         "the_two_files_are_the_same_byte_for_byte": on_disk_first == on_disk_second,
                         "rows": [first["scores_files"][index]["rows"], second["scores_files"][index]["rows"]],
                         "sha256": [on_disk_first, on_disk_second]}
    hashes_hold = all(one[key] for one in scores.values() for key in one if key.startswith("the_"))
    the_same = bool(found["the_same"] and hashes_hold)
    out = {"what_this_is": "stage 1 of WS00-H2016 run a second time (after the fix of 10 Dec) set beside its first run: the rule that decides "
                           "whether stage 2 is started. No return is read and no cell of a scores file",
           "the_rule": "every value of the second gates file equals the first's, place for place, with no tolerance, but for the four that "
                       "name a run; each scores file on disk is the one its gates file names, so the two of an index are the same byte for byte",
           "the_first": {"file": FIRST.name, "commit": first.get("commit"), "tag": first.get("tag"), "minutes": first.get("minutes")},
           "the_second": {"file": SECOND.name, "commit": second.get("commit"), "tag": second.get("tag"), "minutes": second.get("minutes")},
           "not_compared_because_they_name_the_run": list(NAMES_THE_RUN), "places_found_and_not_compared": found["not_compared"],
           "values_compared": found["values_compared"], "differences": found["differences"], "the_gates_files_are_the_same": found["the_same"],
           "scores_files": scores, "THE_SAME": the_same}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"the first: {FIRST.name}, commit {str(first.get('commit'))[:7]}, tag {first.get('tag')} | the second: {SECOND.name}, commit "
          f"{str(second.get('commit'))[:7]}, tag {second.get('tag')}")
    print(f"values compared: {found['values_compared']} | not compared (they name the run): {found['not_compared']} | differences: "
          f"{len(found['differences'])}")
    for one in found["differences"][:40]:
        print(f"   DIFFERENT at {one['where']}: the first {str(one['first'])[:80]!r}, the second {str(one['second'])[:80]!r}")
    for index, one in scores.items():
        print(f"{index} scores: rows {one['rows']} | the first file is the one its gates file names: {one['the_first_file_is_the_one_its_gates_file_names']} "
              f"| the second likewise: {one['the_second_file_is_the_one_its_gates_file_names']} | the same byte for byte: "
              f"{one['the_two_files_are_the_same_byte_for_byte']}")
    print("STAGE 1'S SECOND RESULT IS THE SAME AS ITS FIRST." if the_same else
          "STAGE 1'S SECOND RESULT IS NOT THE SAME AS ITS FIRST: STOP. Stage 2 is not started; this goes to the owner.")
    print(f"wrote {OUT.name}")
    return 0 if the_same else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
