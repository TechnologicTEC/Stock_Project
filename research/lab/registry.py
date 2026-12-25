"""
The registry check (plan task 2.16): each registry file's shape, and the
program's test count.

research/registry/<workstream>.yaml holds what each workstream registered
before it looked (PROGRAM.md principles 2 and 3). This reads the files as
they are and NAMES whatever is wrong. It changes nothing.

SHAPE. A file is a mapping that names its `workstream` and `registered_on`.
Every block that is a list holds entries; each entry needs
  id       unique in the file, starting with the workstream's prefix
           ("ws-06" -> "WS06-", "phase-1" -> "P1-")
  name
  status   starting with one of: pre-registered, tested, exploratory,
           promoted, rejected, watchlist. A check added after registration
           may start with "run" (it says when it was run).
  a result (any field whose name starts with "result")
and the status and the result must agree: "tested" with a result that reads
"not run" is a problem, and so is "pre-registered" with a result that does
not. A tested entry needs a report path.

SINCE 14 DEC 2026 (the owner, 4.5 and 6.9 on report 01a): a stamped run's entry
reads "suspect: with the lead" (a result and a report, as for "tested"); the
harness refuses it. In a workstream's file (any but phase-N.yaml and
ws-00.yaml) the check opens each report a tested or suspect entry names:
there, JSON, made for that entry, and not stamped if the entry says tested.
The lead's files name theirs in words and are not opened. A block named like
a gate is left out of the count in the lead's files only. The lead's word for
a run again is a runs_again_<date> block in phase-N.yaml (`runs_again`); the
check names one anywhere else, and any line that lacks a part.

SINCE 20 DEC 2026 (the owner, his ruling 2b on report 01c): "the registry's
check holds a "tested" entry to its reports: both indexes; tier, sign, seed
and verdict as the reports have them; each report tracked and unchanged
since its commit. Every status after "pre-registered" needs its reports."
Every status after pre-registered (tested, exploratory, promoted, rejected,
watchlist, suspect) needs a report path, in any file; in a workstream's file
each report is opened and held to the entry (`_report_problems`), git asked
in the registry's own git environment. The lead's files still name theirs in
words and are not opened.

SINCE 22 DEC 2026 (the owner): a stamped report nobody has cleared is named under
every status but "suspect: with the lead", "pre-registered" included where the
entry names the report.

SINCE 23 DEC 2026 (the owner, his ruling 1 on WS-06's places): "A workstream writes
every feature so that a higher value is the one predicted to do better. In a
workstream's file the registry check refuses any predicted sign but +1." The
harness does not turn a feature round, so with a sign of -1 its top fifth, its
figure over SPY and its turnover would be about the stocks predicted to do
worst. The lead's files keep the signs they registered.

SINCE 24 DEC 2026: a workstream's combination entry, WSXX-ALL, is held to its
first commit and to the file's first run (`combination_problems`).

THE LEAD'S FILES are a fixed list (the owner, 20 Dec 2026, his ruling 2g:
LEADS_FILES): phase-1.yaml to phase-4.yaml and ws-00.yaml. "phase-N.yaml"
in this file means those four. Any other name is a workstream's.

THE TEST COUNT. The sum of `n_variants_tried` over every entry that is not a
gate or a check of the tool (in the lead's files). What is left out is named
with the reason, for a person to add up: an entry whose count is text, and a
tested entry with no count at all.

A COUNT GIVEN LATER (the owner, 7 Dec 2026: "The three entries: do not edit them.
Add one new dated registry entry that gives each a count with its reason; the
registry check reads it."). An entry's own fields are not edited after its
result is known. So a count it lacks is given by a later block of the same
file, a mapping whose name starts with `counts_added` and says its date:

    counts_added_8_dec_2026:
      WS00-BT:
        n_variants_tried: 18
        reason: why 18

Such a count is added to the total and listed apart, with the block it came
from. It must name an entry of the file that has no number of its own and is
not a gate or a check of the tool, be a whole number, and give its reason;
and one entry is given a count by one later block only. Anything else is a
problem, named, and that count is not added.

WHAT THE HARNESS TAKES FROM AN ENTRY (the owner, 12 Dec 2026, his point 3a):
`registered(feature_id, folder)` gives a new feature's tier, predicted sign
and noise seed from its entry, and refuses, with NotRegistered, everything
its docstring lists: no entry, not "pre-registered", a registry file with
uncommitted changes, a noise seed that another entry's seed field or a
gate's recorded seed holds (the owner, 14 Dec 2026; until then, a number written
anywhere in the registry files). git is asked about the file; nothing is
changed.

A HARNESS CHECK (the same day: "A harness check is marked in a field of its
own, in the lead's files only"): an entry with `harness_check: true`. Only
phase-N.yaml may hold one; the check names one found elsewhere. It is left
out of the test count, as a gate is: it is outside the FDR family.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import yaml

STATUSES = ("pre-registered", "tested", "exploratory", "promoted", "rejected", "watchlist", "suspect")
# A STAMPED RUN (the owner, 14 Dec 2026, his ruling 6.9 on report 01a): "A status for a stamped run ("suspect: with the
# lead"), accepted by the check and refused by the harness." An entry whose report the alarm stamped reads "suspect: with
# the lead" until the lead clears it; the check asks of it what it asks of a tested entry (a result, a report).
SUSPECT = "suspect"
SUSPECT_STATUS = "suspect: with the lead"
# EVERY STATUS AFTER "PRE-REGISTERED" NEEDS ITS REPORTS (the owner, 20 Dec 2026, his ruling 2b on report 01c). A check of the
# lead's that "run"s is not among them: it is not a run of the harness.
AFTER_PRE_REGISTERED = ("tested", "exploratory", "promoted", "rejected", "watchlist", SUSPECT)
# The S&P 500 report's verdict at the registered tier, in the harness's words (research.lab.harness: CLEARS_BOTH,
# NOT_SHOWN; a test holds them the same). The entry's result reads the one its report gives, and not the other (2b).
VERDICTS = ("clears both bars", "not shown")
# The S&P 400's clause in words (the owner, 22 Dec 2026: "The registry's check also holds the entry's result to the S&P 400
# report's clause words."): "on the predicted side: yes" or "no", and for a Tier B entry "clears both bars at 5%: yes" or
# "no"; "no figure" where the report has no mean. The harness writes them in its Markdown from here (`clause_words`). They
# hold a colon, so a result that reads them is written in quotes in the YAML.
CLAUSE_SIDE, CLAUSE_BOTH = "on the predicted side", "clears both bars at 5%"
CLAUSE_ANSWERS = {True: "yes", False: "no", None: "no figure"}
_CLAUSE_ANSWER = r":\s*(no figure|yes|no)\b"
# checks of the tool, not tests of a signal. The third block holds P1-C4 and P1-G9, registered on the night of 11 Dec 2026;
# the fourth holds P1-G10 (Tier B's noise bar), registered on 12 Dec 2026. Left out of the count IN THE LEAD'S FILES
# ONLY (the owner, 14 Dec 2026, 4.5: "Block names left out of the count: in the lead's files only"): in a workstream's file a
# block of the same name is counted like any other.
TOOL_BLOCKS = ("gates", "checks_added_after_registration", "checks_added_11_dec_2026_night", "checks_added_12_dec_2026")
# THE LEAD'S WORD FOR A RUN AGAIN (the owner, 14 Dec 2026, 4.5, and his answer that day): "a dated block runs_again_<date> in
# a lead's registry file ... one line per entry and index with my words, the reason and the earlier report's new name,
# read only from a lead's file that git shows committed." A line:
#
#     runs_again_20_dec_2026:
#       WS06-MOM:
#         sp500:
#           his_words: "..."
#           reason: ...
#           earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
#
# Each line allows one more run of that entry in that index (research.lab.harness). Read from phase-N.yaml only; the
# same block in any other file is a problem the check names, and is never read.
RUNS_AGAIN = "runs_again"
RUN_AGAIN_INDEXES = ("sp500", "sp400")
RUN_AGAIN_FIELDS = ("his_words", "reason", "earlier_report")
# THE LEAD'S WORD THAT CLEARS A STAMPED REPORT (the owner, 20 Dec 2026, his ruling 2h on report 01c): "a suspect report is cleared
# by a clears_<date> block in a lead's file, read by the check as runs_again is. On a stamp the session stops; the second
# index is not run until I rule." A line:
#
#     clears_20_dec_2026:
#       WS06-MOM:
#         sp500:
#           his_words: "..."
#           reason: ...
#           report: research/workstreams/ws_06/results/WS06-MOM_sp500.json
#
# It clears the one report it names: the check then lets its entry read "tested", and the harness runs the entry's other
# index (research.lab.harness). While the report is with the lead its entry reads "suspect: with the lead" and may name
# that report alone; once cleared it goes back to "pre-registered" until its second index has run.
CLEARS = "clears_"
CLEARS_FIELDS = ("his_words", "reason", "report")
THE_LEADS_WORD = {RUNS_AGAIN: {"fields": RUN_AGAIN_FIELDS, "what": "a run again", "said": "a run again is the lead's word"},
                  CLEARS: {"fields": CLEARS_FIELDS, "what": "a clearance", "said": "a suspect report is cleared by the lead's word"}}
RUN = "run"                                                        # a check added after registration says when it was run
COUNTS_ADDED = "counts_added"                                      # a later, dated block that gives entries their counts


FOLDER = Path(__file__).resolve().parents[1] / "registry"          # the working copy's own registry files


class NotRegistered(RuntimeError):
    """The harness will not run this feature: its registration is missing or not in order. Nothing was computed."""


TIERS = ("A", "B")                                                 # PROGRAM.md Section 6.4
SIGNS = (1, -1)
WORKSTREAMS_SIGN = 1                                               # the only one a workstream's file may hold (the owner, 23 Dec 2026)
PRE_REGISTERED = "pre-registered"
HARNESS_CHECK = "harness_check"                                    # the field that marks an entry as a check of the harness
# THE LEAD'S FILES ARE A FIXED LIST (the owner, 20 Dec 2026, his ruling 2g on report 01c): "I change my word of 14 Dec. The
# lead's files are a fixed list in the code: phase-1.yaml to phase-4.yaml and ws-00.yaml. No other name is read as the
# lead's." Until then any phase-N.yaml was, and a workstream's own phase-9.yaml gave a run again, a harness check's mark and
# a tested entry nobody opened. The first four hold the lead's word (a run again) and a harness check; ws-00.yaml does not.
LEADS_PHASE_FILES = ("phase-1.yaml", "phase-2.yaml", "phase-3.yaml", "phase-4.yaml")
# THE SEED RANGE (the owner, 14 Dec 2026, his ruling 6.15 on report 01a): "The harness refuses a seed outside the workstream's
# range (the file's name gives it)." A workstream's file is ws_XX.yaml (PROGRAM.md Section 9) and WS-XX takes its seeds
# from XX,000,001 to XX,999,999 (prompt 11.2). The lead's files, phase-N.yaml and ws-00.yaml, keep their seeds as
# registered. A file whose name is none of these gives no range, and its entries are refused.
WORKSTREAMS_FILE = re.compile(r"ws_(\d{2})\.yaml")
LEADS_OWN_SEEDS = "ws-00.yaml"
LEADS_FILES = (*LEADS_PHASE_FILES, LEADS_OWN_SEEDS)


def is_leads_file(file_name: str) -> bool:
    """One of the lead's files, a fixed list (LEADS_FILES). Every other registry file is read as a workstream's."""
    return file_name in LEADS_FILES


def _tool_block(block, file_name: str) -> bool:
    """A block left out of the count: a gate or a check of the tool, in one of the lead's files only (4.5)."""
    return block in TOOL_BLOCKS and is_leads_file(file_name)


def seed_range(file_name: str) -> tuple[int, int] | None:
    """(the first seed, the last) a workstream's file may register; None for the lead's files, which keep theirs.
    NotRegistered for a file whose name gives no range."""
    if is_leads_file(file_name):
        return None
    found = WORKSTREAMS_FILE.fullmatch(file_name)
    if not found:
        raise NotRegistered(f"{file_name}: the file's name gives no seed range. A workstream registers in research/registry/ws_XX.yaml "
                            "(PROGRAM.md Section 9), and WS-XX takes its seeds from XX,000,001 to XX,999,999. Nothing is run.")
    base = int(found.group(1)) * 1_000_000
    return base + 1, base + 999_999
# git's own variables that say which repository is meant. Inside a git hook they point at the repository the hook runs
# for, so git is asked without them: about the folder the registry is in, and nothing else.
_GITS_OWN = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
             "GIT_PREFIX", "GIT_NAMESPACE")


def git_env() -> dict:
    """The environment git is asked in: the caller's, without the variables that name another repository."""
    return {name: value for name, value in os.environ.items() if name not in _GITS_OWN}


def _git(folder: Path, *args: str) -> tuple[int, str]:
    """(git's exit code, what it printed), asked inside `folder`. An error where git cannot be run at all."""
    try:
        done = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, env=git_env())
    except OSError as exc:
        raise NotRegistered(f"git cannot be asked about {folder}: {exc}. Nothing is run.") from None
    return done.returncode, done.stdout


def not_committed(path) -> str | None:
    """Why git does not show a file committed and unchanged: it does not know the file (untracked or ignored), the file
    has a change or is staged and not committed, or git cannot be asked. None where git shows it committed and unchanged."""
    path = Path(path)
    try:
        known, _ = _git(path.parent, "ls-files", "--error-unmatch", "--", path.name)
        code, shown = _git(path.parent, "status", "--porcelain", "--", path.name)
    except NotRegistered as exc:
        return str(exc)
    if known != 0:
        return "git does not know it (untracked or ignored)"
    if code != 0 or shown.strip():
        return f"it has uncommitted changes ({shown.strip()[:80]})"
    return None


def _whole(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _times_written(text: str, number: int) -> int:
    """How often a whole number is written in a text, as a number of its own: 8122026 and 8,122,026 are the same
    number; 18122026, 81220261 and 8122026.5 are others."""
    plain = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)
    return len(re.findall(rf"(?<![\d.]){number}(?!\d|\.\d)", plain))


def is_seed_field(key) -> bool:
    """A field that records a seed: `seed`, or a name ending in `_seed` (noise_seed, feature_seed)."""
    key = str(key)
    return key == "seed" or key.endswith("_seed")


def _seed_fields(value, where: str = "", *, skip_id=None) -> list[tuple[str, str]]:
    """[(where, what the field holds as text)] for every seed field inside `value`, at any depth: an entry's (named by
    its id), or a block's of its own (named by its block, as P1-G7's runs record theirs). An entry whose id is
    `skip_id` is left out: the entry being checked."""
    found = []
    if isinstance(value, dict):
        has_id = value.get("id") is not None
        if has_id and skip_id is not None and str(value["id"]) == str(skip_id):
            return []
        here = str(value["id"]) if has_id else where
        for key, inner in value.items():
            if is_seed_field(key) and not isinstance(inner, dict):
                found.append((f"{here}, {key}" if here else str(key), _own_text(inner)))
            else:
                found += _seed_fields(inner, here if has_id else (f"{where}, {key}" if where else str(key)), skip_id=skip_id)
    elif isinstance(value, list):
        for inner in value:
            found += _seed_fields(inner, where, skip_id=skip_id)
    return found


def _own_text(value) -> str:
    if isinstance(value, (list, tuple)):
        return " ".join(_own_text(inner) for inner in value)
    return str(value)


def _held_elsewhere(seed: int, entry: dict, paths: list[Path]) -> list[str]:
    """THE SEED RULE (the owner, 14 Dec 2026): "a noise seed is refused if another entry's seed field, or a gate's recorded
    seed, holds the same number. Numbers in words, comments, hashes and results no longer block a seed."

    Where another entry's seed field, or a block's (a gate's recorded seed), holds the number: ["phase-1.yaml: P1-G8,
    seed", ...], commas or not. The entry's own fields are left out. [] where none does. Comments are never read:
    the files are read as YAML."""
    places = []
    for path in paths:
        data, _ = _read(path)
        places += [f"{path.name}: {where}" for where, text in _seed_fields(data or {}, skip_id=entry.get("id"))
                   if _times_written(text, seed)]
    return places


def registered(feature_id: str, folder=None) -> dict:
    """WHAT THE HARNESS TAKES FROM A FEATURE'S REGISTRY ENTRY (the owner, 12 Dec 2026: "The harness reads the feature's
    registry entry by its id. It refuses an id with no entry, an entry not "pre-registered", or a registry file with
    uncommitted changes. It takes the tier, the predicted sign and the noise seed from the entry"):

        {"id", "file", "block", "status", "tier", "predicted_sign", "noise_seed", "harness_check", "commit"}

    `commit` is the commit the registry's working copy stands on. NotRegistered, and nothing else, where:
      - no registry file of the folder holds an entry with this id, or more than one does;
      - the entry's status does not start "pre-registered";
      - the file that holds it has an uncommitted change, or git does not know the file (untracked or ignored), or git
        cannot be asked about the folder: none of these is read as "clean";
      - its tier is not A or B, its predicted sign is not +1 or -1, or its noise seed is not a whole number above zero
        (PROGRAM.md Section 6.4: "What an entry registers before its run"), or its noise seed is written with a leading
        zero, which YAML reads as another number (the owner, 20 Dec 2026, his ruling 2j);
      - its noise seed is outside its workstream's range, which the file's name gives, or the file's name gives no
        range (the owner, 14 Dec 2026; `seed_range`). The lead's files keep their seeds as registered;
      - it is marked a harness check anywhere but in one of the lead's files, phase-N.yaml (the owner, 12 Dec 2026: "A
        harness check is marked in a field of its own, in the lead's files only");
      - its noise seed is held by another entry's seed field, or a gate's recorded seed, in the registry files of the
        folder (the owner, 14 Dec 2026: "a noise seed is refused if another entry's seed field, or a gate's recorded seed,
        holds the same number. Numbers in words, comments, hashes and results no longer block a seed." Until then
        any number written anywhere in the files blocked one). See `_held_elsewhere`;
      - its tier, predicted sign or noise seed differ from the commit that first added it (the owner, 20 Dec 2026, his
        ruling 2a on report 01c: "An entry whose tier, sign or seed differ from the commit that first added it is
        refused"), in whichever registry file that commit held it. See `_as_first_added`.

    folder   the registry files; None: the working copy's own (research/registry)"""
    folder = Path(folder) if folder is not None else FOLDER
    paths = sorted(folder.glob("*.yaml"))
    found = []
    for path in paths:
        data, _ = _read(path)
        found += [(path, block, entry) for block, _, entry in entries(data or {})
                  if isinstance(entry, dict) and str(entry.get("id")) == str(feature_id)]
    if not found:
        raise NotRegistered(f"{feature_id}: no entry with this id in the registry files of {folder}. Register the feature, commit, then run.")
    if len(found) > 1:
        raise NotRegistered(f"{feature_id}: more than one entry has this id ({', '.join(f'{path.name}, {block}' for path, block, _ in found)}).")
    path, block, entry = found[0]
    status = str(entry.get("status") or "").strip()
    if status.lower().startswith(SUSPECT):
        raise NotRegistered(f"{feature_id}: its status is {status[:60]!r}: its report was stamped, and it is with the lead until the "
                            f"lead clears it (the owner, 14 Dec 2026, 6.9: \"{SUSPECT_STATUS}\", refused by the harness). Once a clears_<date> line "
                            f"of a lead's file clears it, the entry reads \"{PRE_REGISTERED}\" again until its second index has run. Nothing is run.")
    if not status.lower().startswith(PRE_REGISTERED):
        raise NotRegistered(f"{feature_id}: its status is {status[:60]!r}, not \"{PRE_REGISTERED}\". The harness runs an entry before "
                            "its result is recorded, once.")

    code, _ = _git(folder, "rev-parse", "--show-toplevel")
    if code != 0:
        raise NotRegistered(f"{feature_id}: git cannot be asked about {folder} (it is not inside a git working copy), so "
                            f"{path.name} cannot be shown to be committed.")
    code, _ = _git(folder, "ls-files", "--error-unmatch", "--", path.name)
    if code != 0:
        raise NotRegistered(f"{feature_id}: git does not know {path.name} (it is untracked or ignored). Commit the registration first.")
    code, shown = _git(folder, "status", "--porcelain", "--", path.name)
    if code != 0 or shown.strip():
        raise NotRegistered(f"{feature_id}: {path.name} has uncommitted changes ({shown.strip()[:80]}). Commit the registration first.")
    code, commit = _git(folder, "rev-parse", "HEAD")
    if code != 0 or not commit.strip():
        raise NotRegistered(f"{feature_id}: git gives no commit for {folder}.")

    tier, sign, seed, check = entry.get("tier"), entry.get("predicted_sign"), entry.get("noise_seed"), entry.get(HARNESS_CHECK, False)
    if tier not in TIERS:
        raise NotRegistered(f"{feature_id}: its tier is {tier!r}; an entry registers its tier, A or B, before its run.")
    if not _whole(sign) or sign not in SIGNS:
        raise NotRegistered(f"{feature_id}: its predicted sign is {sign!r}; an entry registers its predicted sign, +1 or -1, before its run.")
    if not _whole(seed) or seed <= 0:
        raise NotRegistered(f"{feature_id}: its noise seed is {seed!r}; an entry registers its noise seed, one whole number, before its run.")
    written = seeds_with_a_leading_zero(path).get(str(entry["id"]))
    if written is not None:
        raise NotRegistered(f"{feature_id}: its noise seed is written {written}, with a leading zero, which YAML reads as {seed:,}. Write the "
                            "seed with no leading zero (the owner, 20 Dec 2026, 2j). Nothing is run.")
    allowed = seed_range(path.name)
    own = "" if allowed is None else f"WS{WORKSTREAMS_FILE.fullmatch(path.name).group(1)}-"
    if not str(entry["id"]).startswith(own):                 # a file renamed to another workstream's takes no range of it (D12)
        raise NotRegistered(f"{feature_id}: its id does not start with {own}, and it is in {path.name}. An entry is in its own "
                            "workstream's file, whose name gives its seed range (the owner, 20 Dec 2026, 2g). Nothing is run.")
    if allowed is not None and not allowed[0] <= seed <= allowed[1]:
        raise NotRegistered(f"{feature_id}: its noise seed {seed:,} is outside {path.name}'s range, {allowed[0]:,} to {allowed[1]:,} "
                            "(prompt 11.2: WS-XX takes its seeds from XX,000,001 to XX,999,999). Nothing is run.")
    if not isinstance(check, bool):
        raise NotRegistered(f"{feature_id}: its harness check field is {check!r}; it is true or false.")
    if check and path.name not in LEADS_PHASE_FILES:
        raise NotRegistered(f"{feature_id}: it is marked a harness check in {path.name}; only one of the lead's files (phase-1.yaml to phase-4.yaml) "
                            "may hold a harness check.")
    elsewhere = _held_elsewhere(seed, entry, paths)
    if elsewhere:
        shown = ", ".join(elsewhere[:8]) + (f", and {len(elsewhere) - 8} more" if len(elsewhere) > 8 else "")
        raise NotRegistered(f"{feature_id}: its noise seed {seed} is held by another seed field of the registry files ({shown}). "
                            "A noise seed is a number no other entry's seed field, and no gate's recorded seed, holds.")
    first, then = _as_first_added(feature_id, folder)
    for field, said in (("tier", "tier"), ("predicted_sign", "predicted sign"), ("noise_seed", "noise seed")):
        if then.get(field) != entry.get(field) or type(then.get(field)) is not type(entry.get(field)):
            raise NotRegistered(f"{feature_id}: its {said} is {entry.get(field)!r}, and the commit that first added it ({first[:7]}) gave "
                                f"{then.get(field)!r}. An entry whose tier, sign or seed differ from the commit that first added it is "
                                "refused (the owner, 20 Dec 2026, his ruling 2a on report 01c). Nothing is run.")
    return {"id": str(entry["id"]), "file": path.name, "block": str(block), "status": status, "tier": tier, "predicted_sign": sign,
            "noise_seed": seed, "harness_check": check, "commit": commit.strip()}


def _as_first_added(feature_id: str, folder: Path, history_of: str = "HEAD") -> tuple[str, dict]:
    """(the commit that first added the entry, the entry as that commit has it): the first commit in git's history of
    the registry folder whose registry files hold an entry with this id, in any of them (an entry moved to another file
    is still held to where it was first added). git's pickaxe finds the commits where the id's text was added or taken
    away; each is read, oldest first, until one holds the entry. NotRegistered where none does.

    history_of   the commit whose history is asked: the working copy's own, HEAD, or one being merged in"""
    code, shown = _git(folder, "log", "--reverse", "--format=%H", "-S", str(feature_id), history_of, "--", ".")
    for commit in (line.strip() for line in shown.splitlines() if code == 0 and line.strip()):
        listed, names = _git(folder, "ls-tree", "--name-only", commit, "--", ".")
        for name in (one.strip() for one in names.splitlines() if listed == 0 and one.strip().endswith(".yaml")):
            read, text = _git(folder, "show", f"{commit}:./{Path(name).name}")
            try:
                data = yaml.safe_load(text) if read == 0 else None
            except yaml.YAMLError:
                data = None
            for _, _, entry in entries(data if isinstance(data, dict) else {}):
                if isinstance(entry, dict) and str(entry.get("id")) == str(feature_id):
                    return commit, entry
    raise NotRegistered(f"{feature_id}: git shows no commit that added this entry to the registry files of {folder}, so what it first "
                        "registered cannot be read. Nothing is run.")


def _leads_word_problems(kind: str, block: str, found) -> list[str]:
    """What is wrong with one block of the lead's word in a lead's file, a runs_again_<date> or a clears_<date> (`kind`,
    one of THE_LEADS_WORD). [] where nothing is."""
    fields = THE_LEADS_WORD[kind]["fields"]
    if not isinstance(found, dict):
        return [f"{block}: is not a mapping of entry ids"]
    problems = []
    for entry_id, by_index in found.items():
        if not isinstance(by_index, dict):
            problems.append(f"{block}: {entry_id}: not a mapping of indexes, each with {', '.join(fields)}")
            continue
        for index, line in by_index.items():
            where = f"{block}: {entry_id}, {index}"
            if index not in RUN_AGAIN_INDEXES:
                problems.append(f"{where}: the index is {' or '.join(RUN_AGAIN_INDEXES)}")
                continue
            line = line if isinstance(line, dict) else {}
            problems += [f"{where}: no {name}" for name in fields if not str(line.get(name) or "").strip()]
    return problems


def _leads_word(kind: str, feature_id: str, index: str, folder, *, the_check_asks: bool = False) -> list[dict]:
    """Every line of the lead's word of this kind for one entry and index, from the lead's phase files that git shows
    committed; NotRegistered as `runs_again` says.

    the_check_asks   the registry check, and no run: a lead's file an unfinished merge brings is read as the commit being merged
                     in has it (`_brought_by_the_merge`). A run is never made in the middle of a merge"""
    folder = Path(folder) if folder is not None else FOLDER
    fields, what = THE_LEADS_WORD[kind]["fields"], THE_LEADS_WORD[kind]["what"]
    found = []
    for path in sorted(folder.glob("*.yaml")):
        if path.name not in LEADS_PHASE_FILES:
            continue
        data, _ = _read(path)
        blocks = [(str(block), lines) for block, lines in (data or {}).items() if str(block).startswith(kind)]
        if not blocks:
            continue
        held = not_committed(path)
        if held and not (the_check_asks and _brought_by_the_merge(path.name, path.parent)):
            raise NotRegistered(f"{feature_id}: {path.name} holds the lead's word for {what}, and {held}. The lead's word is read only from a "
                                "lead's file that git shows committed. Nothing is run.")
        for block, lines in blocks:
            of_entry = lines.get(feature_id) if isinstance(lines, dict) else None
            line = of_entry.get(index) if isinstance(of_entry, dict) else None
            if line is None:
                continue
            bad = _leads_word_problems(kind, block, {feature_id: {index: line}})
            if bad:
                raise NotRegistered(f"{feature_id}: {path.name}, {'; '.join(bad)}. A bad line of the lead's word is refused, not read. Nothing is run.")
            found.append({"file": path.name, "block": block, **{name: str(line[name]).strip() for name in fields}})
    return found


def clears(feature_id: str, index: str, folder=None, *, the_check_asks: bool = False) -> list[dict]:
    """THE LEAD'S WORD THAT CLEARS A STAMPED REPORT of one entry in one index (the owner, 20 Dec 2026, his ruling 2h): every
    line of a clears_<date> block in the lead's files that names this entry and index:
    [{"file", "block", "his_words", "reason", "report"}]. A line clears the one report it names. [] where none does.
    Read, and refused with NotRegistered, exactly as `runs_again` is."""
    return _leads_word(CLEARS, feature_id, index, folder, the_check_asks=the_check_asks)


def is_cleared(feature_id: str, index: str, report: str, folder=None, *, the_check_asks: bool = False) -> bool:
    """Whether the lead's word clears this report (its path from the root of the working copy)."""
    return any(Path(line["report"]).as_posix() == Path(report).as_posix()
               for line in clears(feature_id, index, folder, the_check_asks=the_check_asks))


def runs_again(feature_id: str, index: str, folder=None) -> list[dict]:
    """THE LEAD'S WORD FOR A RUN AGAIN of one entry in one index (the owner, 14 Dec 2026, 4.5): every line of a
    runs_again_<date> block in the lead's files (phase-N.yaml) that names this entry and index, file by file and block
    by block as written:
    [{"file", "block", "his_words", "reason", "earlier_report"}]. Each line allows one more run. [] where none does.

    NotRegistered where a lead's file that holds such a block has an uncommitted change or is not known to git (read
    only from a lead's file that git shows committed, his words), or where a line for this entry and index lacks
    his words, the reason or the earlier report's new name: a bad line is refused, never read as no line. A block in
    any other file is never read.

    folder   the registry files; None: the working copy's own (research/registry)"""
    return _leads_word(RUNS_AGAIN, feature_id, index, folder)


def prefix_of(workstream: str) -> str:
    """The start of every id in a workstream's file: "ws-06" -> "WS06-", "phase-1" -> "P1-"."""
    found = re.fullmatch(r"(ws|phase)-(\d+)", str(workstream).strip().lower())
    if not found:
        return ""
    return ("WS" if found.group(1) == "ws" else "P") + found.group(2) + "-"


def _read(path) -> tuple[dict | None, str | None]:
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        return None, f"{Path(path).name}: cannot be read ({type(exc).__name__})"
    if not isinstance(data, dict):
        return None, f"{Path(path).name}: is not a mapping of blocks"
    return data, None


def seeds_with_a_leading_zero(path) -> dict[str, str]:
    """{entry id: its noise seed as the file writes it} for every entry whose seed is a number written with a leading zero
    (the owner, 20 Dec 2026, his ruling 2j: "a seed with a leading zero refused (1.12)"). YAML reads 0571600000 as the octal
    number 99,024,896, so the file's own text is asked, not the number read from it."""
    try:
        top = yaml.compose(Path(path).read_text(encoding="utf-8"), Loader=yaml.SafeLoader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}                                            # `_read` names a file that cannot be read
    found, left, seen = {}, [top], set()
    while left:
        node = left.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            left += node.value
        elif isinstance(node, yaml.MappingNode):
            left += [value for _, value in node.value]
            here = {key.value: value for key, value in node.value if isinstance(key, yaml.ScalarNode)}
            seed, own = here.get("noise_seed"), here.get("id")
            if isinstance(seed, yaml.ScalarNode) and isinstance(own, yaml.ScalarNode) and seed.tag.endswith(":int"):
                digits = seed.value.lstrip("+-")
                if len(digits) > 1 and digits.startswith("0"):
                    found[own.value] = seed.value
    return found


def entries(data: dict) -> list[tuple[str, int, dict]]:
    """[(block, place in the block from 1, entry)] for every block that is a list."""
    return [(block, n, entry) for block, found in data.items() if isinstance(found, list) for n, entry in enumerate(found, start=1)]


def _is_count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def later_counts(data: dict, file_name: str = LEADS_OWN_SEEDS) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """({entry id: (count, the block that gives it)}, what is wrong with the later counts) from the blocks
    of one file whose name starts with `counts_added`. A count with a problem is not in the first. `file_name` says
    whether a block named like a gate is left out (the lead's files) or counted (a workstream's)."""
    own = {str(entry["id"]): (block, entry) for block, _, entry in entries(data) if isinstance(entry, dict) and entry.get("id")}
    given: dict[str, list[tuple[int, str]]] = {}
    problems = []
    for block, found in data.items():
        if not str(block).startswith(COUNTS_ADDED):
            continue
        if not isinstance(found, dict):
            problems.append(f"{block}: is not a mapping of entry ids")
            continue
        for entry_id, said in found.items():
            entry_id, where = str(entry_id), f"{block}: {entry_id}"
            said = said if isinstance(said, dict) else {}
            count = said.get("n_variants_tried")
            if entry_id not in own:
                problems.append(f"{where}: no such entry in this file")
            elif _tool_block(own[entry_id][0], file_name):
                problems.append(f"{where}: a gate or a check of the tool is not counted")
            elif _is_count(own[entry_id][1].get("n_variants_tried")):
                problems.append(f"{where}: the entry has a count of its own ({own[entry_id][1]['n_variants_tried']})")
            elif not _is_count(count) or count < 0:
                problems.append(f"{where}: the count is not a whole number")
            elif not str(said.get("reason") or "").strip():
                problems.append(f"{where}: no reason")
            else:
                given.setdefault(entry_id, []).append((count, str(block)))
    for entry_id, found in given.items():
        if len(found) > 1:
            problems.append(f"{entry_id}: given a count by more than one later entry ({', '.join(block for _, block in found)})")
    return {entry_id: found[0] for entry_id, found in given.items() if len(found) == 1}, problems


def _status(entry: dict) -> str | None:
    text = str(entry.get("status") or "").strip().lower()
    for known in STATUSES:
        if text.startswith(known):
            return known
    return RUN if text.startswith(RUN) else None


def _results(entry: dict) -> list[str]:
    return [str(value).strip() for key, value in entry.items() if str(key).startswith("result") and value is not None]


def _report_paths(entry: dict) -> list[str]:
    """The reports an entry names: every field whose name starts with report_path, each one path or a list of them."""
    found = []
    for key, value in entry.items():
        if str(key).startswith("report_path") and value:
            found += [str(one).strip() for one in (value if isinstance(value, list) else [value]) if str(one).strip()]
    return found


def _being_merged_in(root: Path) -> list[str]:
    """The commits a merge that is not finished is bringing in (git's MERGE_HEAD), or [] where no merge is under way.

    AN UNFINISHED MERGE IS NOT READ AS A FINISHED ONE (the owner, 25 Dec 2026). Until the merge is a commit, HEAD is this
    branch's own last commit and has nothing of what the merge brings. The pre-commit hook runs this check at that moment: after a
    conflict is put right, and before the commit. So where HEAD does not hold a thing, the check asks these commits for it."""
    code, where = _git(root, "rev-parse", "--git-path", "MERGE_HEAD")
    path = Path(root) / where.strip()
    return path.read_text(encoding="utf-8").split() if code == 0 and where.strip() and path.is_file() else []


def _brought_by_the_merge(relative: str, root: Path) -> str | None:
    """The commit being merged in that has this file exactly as it is staged and as it is on disk; None where none has, and
    where no merge is under way. So a file changed on the way, staged or not, is not taken for the one that commit holds."""
    for commit in _being_merged_in(root):
        held, _ = _git(root, "cat-file", "-e", f"{commit}:./{relative}")
        staged, _ = _git(root, "diff", "--cached", "--quiet", commit, "--", relative)
        on_disk, _ = _git(root, "diff", "--quiet", "--", relative)
        if held == staged == on_disk == 0:
            return commit
    return None


def _tracked_and_unchanged(relative: str, root: Path) -> str | None:
    """What is wrong with a report as git holds it (the owner, 20 Dec 2026, 2b: "each report tracked and unchanged since its
    commit"), asked in the registry's git environment (`_git`): None where git tracks it, the working copy holds no
    change to it, and its content is the content of the commit that added it. While a merge is unfinished, a report it brings
    is held to the history of the commit that brings it (`_brought_by_the_merge`)."""
    code, _ = _git(root, "ls-files", "--error-unmatch", "--", relative)
    if code != 0:
        return "is not tracked by git"
    code, shown = _git(root, "status", "--porcelain", "--", relative)
    committed_in = "HEAD" if code == 0 and not shown.strip() else _brought_by_the_merge(relative, root)
    if committed_in is None:
        return "has a change git has not committed"
    code, added = _git(root, "log", "-1", "--format=%H", "--diff-filter=AR", committed_in, "--", relative)
    added = added.strip()
    if code != 0 or not added:
        return "has no commit that added it"
    code, both = _git(root, "rev-parse", f"{added}:./{relative}", f"{committed_in}:./{relative}")      # its content then, and now
    if code != 0 or len(both.split()) != 2 or len(set(both.split())) != 1:
        return f"has been changed since the commit that added it ({added[:7]})"
    return None


def clause_words(clause: dict) -> list[tuple[str, str]]:
    """[(what is asked, the answer)] of a report's S&P 400's clause, in the words the report and the entry's result read."""
    out = [(CLAUSE_SIDE, CLAUSE_ANSWERS[clause.get("on_the_predicted_side")])]
    if "clears_both_at_5_percent" in clause:
        out.append((CLAUSE_BOTH, CLAUSE_ANSWERS[clause["clears_both_at_5_percent"]]))
    return out


def _clause_problems(where: str, report: dict, said: str) -> list[str]:
    """What of the S&P 400 report's clause the entry's result (`said`, in lower case) does not read, or reads otherwise too."""
    clause = report.get("the_sp400s_clause")
    if not isinstance(clause, dict):
        return [f"{where} gives no S&P 400's clause"]
    problems = []
    for asked, answer in clause_words(clause):
        found = re.findall(re.escape(asked) + _CLAUSE_ANSWER, said)
        others = [other for other in found if other != answer]
        if answer not in found:
            problems.append(f"{where} reads '{asked}: {answer}', and the entry's result does not")
        elif others:
            problems.append(f"{where} reads '{asked}: {answer}', and the entry's result also reads '{asked}: {others[0]}'")
    return problems


def _stamp_problems(where: str, entry_id: str, entry: dict, report: dict, relative: str, folder: Path) -> list[str]:
    """A STAMPED REPORT NOBODY HAS CLEARED (the owner, 22 Dec 2026: "the check names it under every status but "suspect: with
    the lead""): what is wrong with an entry that names this report under the status it reads. [] where the report is not
    stamped, where the entry is with the lead, or where the lead's word clears it (`clears`, read from `folder`)."""
    if report.get("may_be_recorded_as_tested") is not False or str(entry.get("status") or "").strip().lower().startswith(SUSPECT_STATUS):
        return []
    try:
        cleared, why = is_cleared(entry_id, str(report.get("universe")), relative, folder, the_check_asks=True), ""
    except NotRegistered as exc:
        cleared, why = False, f". The lead's word cannot be read: {exc}"
    if cleared:
        return []
    return [f"{where} is stamped {report.get('stamp')!r}, and the entry reads {str(entry.get('status'))[:60]!r}: its status is "
            f"'{SUSPECT_STATUS}' until the lead clears it, in a clears_<date> line of a lead's file{why}"]


def _stamped_and_pre_registered(name: str, entry_id: str, entry: dict, root: Path) -> list[str]:
    """The same of a pre-registered entry that names a report (one whose second index has not run): a cleared entry goes
    back to "pre-registered", and one nobody cleared does not. Nothing else is asked of a report here."""
    problems = []
    for relative in _report_paths(entry):
        try:
            report = json.loads((root / relative).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if isinstance(report, dict) and (report.get("registered") or {}).get("id") == entry_id:
            problems += _stamp_problems(f"{name}: {entry_id}: its report {relative}", entry_id, entry, report, relative, root / "research" / "registry")
    return problems


def _report_problems(name: str, entry_id: str, entry: dict, status: str, root: Path) -> list[str]:
    """THE CHECK OPENS THE REPORT A TESTED ENTRY NAMES (the owner, 14 Dec 2026, 4.5), in a workstream's file: each report is
    there, is JSON, was made for this entry; and a report the alarm stamped is not recorded as tested (6.9: its status
    is "suspect: with the lead" until the lead clears it). Paths are from the root of the working copy the file is in.

    AND HOLDS THE ENTRY TO ITS REPORTS (the owner, 20 Dec 2026, his ruling 2b on report 01c: "both indexes; tier, sign, seed
    and verdict as the reports have them; each report tracked and unchanged since its commit"), for every status after
    "pre-registered": a report git does not track, or that has changed since the commit that added it; a tier,
    predicted sign or noise seed other than the one the report ran on; an S&P 500 report whose verdict at the registered
    tier ("not shown" or "clears both bars") the entry's result does not read, or whose other verdict the result reads
    too; and no report, among those that can be read and were made for the entry, for either index. And (the owner, 22 Dec
    2026) an S&P 400 report whose clause the entry's result does not read in its words (`clause_words`), or reads otherwise too.

    A STAMPED REPORT is named under every status but "suspect: with the lead" until the lead's word clears it (the owner, 20 Dec
    2026, 2h, and 22 Dec 2026; `_stamp_problems`). A suspect entry with a stamped report needs none for the index it has not run."""
    problems, indexes, with_the_lead = [], set(), False
    folder = root / "research" / "registry"
    said = " ".join(_results(entry)).lower()
    of_the_sp500 = re.sub(re.escape(CLAUSE_BOTH) + _CLAUSE_ANSWER, "", said)            # the clause's words are not the verdict's
    for relative in _report_paths(entry):
        where = f"{name}: {entry_id}: its report {relative}"
        path = root / relative
        if not path.is_file():
            problems.append(f"{where} is not there")
            continue
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            problems.append(f"{where} cannot be read as a harness report ({type(exc).__name__})")
            continue
        made_for = ((report.get("registered") or {}).get("id") if isinstance(report, dict) else None)
        if made_for != entry_id:
            problems.append(f"{where} was made for {made_for}, not for this entry")
            continue
        stamped = report.get("may_be_recorded_as_tested") is False
        with_the_lead = with_the_lead or (stamped and status == SUSPECT)
        problems += _stamp_problems(where, entry_id, entry, report, relative, folder)
        held = _tracked_and_unchanged(relative, root)
        if held:
            problems.append(f"{where} {held}")
        if "combines" in entry and list((report.get("feature") or {}).get("inputs") or []) != entry["combines"]:
            problems.append(f"{where} was made from other members than the entry's list, or in another order")
        ran = report.get("registered") or {}
        for field, words in (("tier", "tier"), ("predicted_sign", "predicted sign"), ("noise_seed", "noise seed")):
            if ran.get(field) != entry.get(field) or type(ran.get(field)) is not type(entry.get(field)):
                problems.append(f"{where} ran as {words} {ran.get(field)!r}, and the entry reads {entry.get(field)!r}")
        universe = report.get("universe")
        if universe in RUN_AGAIN_INDEXES:
            indexes.add(universe)
        if universe == "sp500":
            reads = str((report.get("verdict_at_the_registered_tier") or {}).get("reads") or "")
            if reads not in VERDICTS:
                problems.append(f"{where} gives no verdict at the registered tier")
            elif reads not in of_the_sp500:
                problems.append(f"{where} reads {reads!r}, and the entry's result does not")
            else:
                also = [other for other in VERDICTS if other != reads and other in of_the_sp500]
                if also:
                    problems.append(f"{where} reads {reads!r}, and the entry's result also reads {also[0]!r}")
        elif universe == "sp400":
            problems += _clause_problems(where, report, said)
    if not with_the_lead:                                    # on a stamp the session stops: the other index has not run (2h)
        problems += [f"{name}: {entry_id}: {status}, and no report for the {index}" for index in RUN_AGAIN_INDEXES if index not in indexes]
    return problems


def _words(value) -> str:
    return " ".join(str(value or "").split())


def _entry_at(folder: Path, commit: str, file_name: str, entry_id: str) -> tuple[bool, dict | None, list[str]]:
    """(whether git has the commit, the entry in the registry file as that commit has it or None, the ids of every entry of
    the file there)."""
    known, _ = _git(folder, "cat-file", "-e", f"{commit}^{{commit}}")
    code, text = _git(folder, "show", f"{commit}:./{file_name}")
    try:
        data = yaml.safe_load(text) if code == 0 else None
    except yaml.YAMLError:
        data = None
    found = {str(entry["id"]): entry for _, _, entry in entries(data if isinstance(data, dict) else {}) if isinstance(entry, dict) and entry.get("id")}
    return known == 0, found.get(entry_id), list(found)


def runs_of(path) -> list[tuple[str, str]]:
    """[(the file's name, the commit the run was made from)] for every run of a workstream's entries that left a record or a
    report in its results folder, still there or only in git's history (the reflog included), as the harness counts them."""
    path = Path(path).resolve()
    root, folder = path.parents[2], path.parent
    data, _ = _read(path)
    ids = {str(entry["id"]) for _, _, entry in entries(data or {}) if isinstance(entry, dict) and entry.get("id")}
    results = f"research/workstreams/{path.stem}/results"
    of_a_run = re.compile(rf"(.+)_(?:{'|'.join(RUN_AGAIN_INDEXES)})(?:_record\d+|_run\d+)?\.json")
    texts: dict[str, str] = {}
    code, shown = _git(root, "log", "--all", "--reflog", "--format=commit %H", "--name-only", "--diff-filter=AR", "--", results)
    commit = ""
    for line in (shown if code == 0 else "").splitlines():
        if line.startswith("commit "):
            commit = line[len("commit "):]
        elif (hit := of_a_run.fullmatch(Path(line).name)) and hit.group(1) in ids and Path(line).name not in texts:
            texts[Path(line).name] = _git(root, "show", f"{commit}:{line}")[1]
    for one in sorted((root / results).glob("*.json")):
        if (hit := of_a_run.fullmatch(one.name)) and hit.group(1) in ids:
            texts[one.name] = one.read_text(encoding="utf-8", errors="replace")
    out = []
    for name, text in sorted(texts.items()):
        try:
            made = json.loads(text)
            made_from = made.get("commit") or (made.get("registered") or {}).get("commit")
        except (ValueError, AttributeError):
            made_from = None
        out.append((name, str(made_from or "")))
    return out


def combination_problems(path) -> list[str]:
    """THE COMBINATION ENTRY, WSXX-ALL (research/plans/combination-entry-design.md, approved 23 Dec 2026; built 24 Dec 2026): what is
    wrong with a workstream's. [] where nothing is, and for a file that has none.

    AS REGISTERED: there is one, named WSXX-ALL; it is tier B and one test; it has a reason for one index only where every
    member has one; its definition is the lab's words (research.lab.features.combination.DEFINITION); and `combines` names
    every other entry of the commit that first added it, all of them registered in that commit. Before that commit is made
    the file as it is stands for it, so that the hook refuses a bad registration.
    SINCE THEN: the definition is as it was, and nobody has joined the list. A member leaves it only by a dated line, which
    stays, as the member's own entry does:

        taken_out:
          WS02-ACCRUALS:
            date: 2026-12-28
            reason: ...

    AND NOT AFTER THE FILE'S FIRST RUN: each run names the commit it was made from (`runs_of`), and the list there is the list
    now. So a run made before the combination was registered is named too."""
    from research.lab.features.combination import DEFINITION, ENDS_IN

    path = Path(path).resolve()
    data, _ = _read(path)
    name, folder = path.name, path.parent
    of_file = {str(entry["id"]): entry for _, _, entry in entries(data or {}) if isinstance(entry, dict) and entry.get("id")}
    own = f"{prefix_of((data or {}).get('workstream') or '')}{ENDS_IN[1:]}"
    problems = [f"{name}: {entry_id}: a workstream's combination is {own}, and there is one" for entry_id in of_file if entry_id.endswith(ENDS_IN) and entry_id != own]
    problems += [f"{name}: {entry_id}: only {own} holds combines" for entry_id, entry in of_file.items()
                 if "combines" in entry and not entry_id.endswith(ENDS_IN)]
    if own not in of_file:
        return problems
    entry, others, who = of_file[own], [entry_id for entry_id in of_file if entry_id != own], f"{name}: {own}"

    listed = entry.get("combines")
    if not isinstance(listed, list) or not listed:
        return problems + [f"{who}: combines is not a list of this file's entries"]
    listed = [str(one) for one in listed]
    problems += [f"{who}: its list names {one} twice" for one in sorted({one for one in listed if listed.count(one) > 1})]
    problems += [f"{who}: its list names {one}, which is not another entry of this file" for one in listed if one not in others]
    if entry.get("tier") != "B":
        problems.append(f"{who}: its tier is {entry.get('tier')!r}; a combination is tier B")
    if entry.get("n_variants_tried") != 1:
        problems.append(f"{who}: its n_variants_tried is {entry.get('n_variants_tried')!r}; a combination is one test, 1")
    if not _none(entry.get("reason_for_one_index")) and any(_none(of_file[one].get("reason_for_one_index")) for one in listed if one in others):
        problems.append(f"{who}: it gives a reason for one index, and not every member has one")
    if _words(entry.get("definition")) != _words(DEFINITION):
        problems.append(f"{who}: its definition is not the lab's words (research.lab.features.combination.DEFINITION)")
    taken = entry.get("taken_out") or {}
    if not isinstance(taken, dict):
        return problems + [f"{who}: taken_out is not a mapping of entry ids, each with a date and a reason"]
    for one, line in taken.items():
        line = line if isinstance(line, dict) else {}
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(line.get("date"))):
            problems.append(f"{who}: the line that takes out {one} has no date (2026-12-28, say)")
        if not str(line.get("reason") or "").strip():
            problems.append(f"{who}: the line that takes out {one} has no reason")
        if one in listed:
            problems.append(f"{who}: {one} is taken out and still in the list")

    if _git(folder, "rev-parse", "--show-toplevel")[0] != 0:
        return problems + [f"{who}: git cannot be asked about {folder.name}, so what the entry first registered cannot be read"]
    before, first, at_first = "HEAD", entry, others          # not committed yet: the hook asks before the commit is made
    try:
        commit, first = _as_first_added(own, folder)
    except NotRegistered:                                    # or committed on a branch whose merge is not finished
        commit = None
        for merged_in in _being_merged_in(folder):
            try:
                commit, first = _as_first_added(own, folder, merged_in)
                break
            except NotRegistered:
                continue
    if commit:
        before, at_first = f"{commit}^", [one for one in _entry_at(folder, commit, name, own)[2] if one != own]
    first_listed = [str(one) for one in first.get("combines") or []] if isinstance(first.get("combines"), list) else []
    problems += [f"{who}: {one} was registered in an earlier commit; a combination is registered in one commit with every entry it combines"
                 for one in _entry_at(folder, before, name, own)[2] if one != own]
    problems += [f"{who}: its list does not name {one}, an entry of the commit that first added it" for one in at_first if one not in first_listed]
    if _words(first.get("definition")) != _words(entry.get("definition")):
        problems.append(f"{who}: its definition has changed since the commit that first added it")
    problems += [f"{who}: {one} has left the list with no dated line under taken_out" for one in first_listed if one not in listed and one not in taken]
    problems += [f"{who}: {one} joined the list after its first commit; an entry registered later is not in the combination"
                 for one in listed if one not in first_listed]
    problems += [f"{who}: it takes out {one}, which was not in it" for one in taken if one not in first_listed]
    problems += [f"{who}: {one} is no longer in the file; a member taken out keeps its own entry" for one in first_listed if one not in of_file]

    asked: dict[str, tuple] = {}
    for run, made_from in runs_of(path):
        if made_from not in asked:
            asked[made_from] = _entry_at(folder, made_from, name, own) if made_from else (False, None, [])
        known, then, _ = asked[made_from]
        if not known:
            problems.append(f"{who}: git has no commit {made_from[:7] or '(none is named)'}, which {run} was made from, so the list it ran on is not known")
        elif then is None:
            problems.append(f"{who}: {run} ran before {own} was registered; a combination is registered before any entry runs")
        elif set(map(str, then.get("combines") or [])) != set(listed):
            problems.append(f"{who}: the list has changed since {run} was made; after the file's first run no member is taken out for any reason")
    return problems


def _none(value) -> bool:
    return _words(value).lower() in ("", "none")


def check_file(path) -> list[str]:
    """What is wrong with one registry file, each problem naming its entry. [] where nothing is."""
    data, problem = _read(path)
    if problem:
        return [problem]
    name = Path(path).name
    lead = is_leads_file(name)
    root = Path(path).resolve().parents[2]                   # <root>/research/registry/<name>
    problems = []
    if not data.get("workstream"):
        problems.append(f"{name}: the file names no workstream")
    if not data.get("registered_on"):
        problems.append(f"{name}: the file does not say when it was registered")
    prefix = prefix_of(data.get("workstream") or "")
    seen: set[str] = set()
    for block, place, entry in entries(data):
        if not isinstance(entry, dict) or not entry.get("id"):
            problems.append(f"{name}: {block}, entry {place}: no id")
            continue
        entry_id = str(entry["id"])
        if entry_id in seen:
            problems.append(f"{name}: {entry_id}: the id is used twice")
        seen.add(entry_id)
        if prefix and not entry_id.startswith(prefix):
            problems.append(f"{name}: {entry_id}: the id does not start with {prefix}")
        if not str(entry.get("name") or "").strip():
            problems.append(f"{name}: {entry_id}: no name")
        if entry.get(HARNESS_CHECK) and name not in LEADS_PHASE_FILES:
            problems.append(f"{name}: {entry_id}: a harness check, and only the lead's files (phase-1.yaml to phase-4.yaml) may hold one")
        if not lead and "predicted_sign" in entry and not (_whole(entry["predicted_sign"]) and entry["predicted_sign"] == WORKSTREAMS_SIGN):
            problems.append(f"{name}: {entry_id}: the predicted sign is {entry['predicted_sign']!r}; a workstream's is {WORKSTREAMS_SIGN:+d}: it "
                            "writes every feature so that a higher value is the one predicted to do better (the owner, 23 Dec 2026)")
        status = _status(entry)
        if status is None or (status == RUN and not _tool_block(block, name)):
            problems.append(f"{name}: {entry_id}: the status {str(entry.get('status') or '')[:60]!r} does not start with one of "
                            f"{', '.join(STATUSES)}")
            continue
        found = _results(entry)
        if not found:
            problems.append(f"{name}: {entry_id}: no result (a test that has not run says 'not run')")
            continue
        not_run = [text for text in found if text.lower().startswith("not run")]
        if status in ("tested", SUSPECT) and not_run:
            problems.append(f"{name}: {entry_id}: the status says {status} and the result reads 'not run'")
        if status == "pre-registered" and len(not_run) != len(found):
            problems.append(f"{name}: {entry_id}: the status says pre-registered and there is a result")
        if status in AFTER_PRE_REGISTERED and not _report_paths(entry):
            problems.append(f"{name}: {entry_id}: {status}, and no report path")
        elif status in AFTER_PRE_REGISTERED and not lead:
            problems += _report_problems(name, entry_id, entry, status, root)
        elif status == PRE_REGISTERED and not lead:
            problems += _stamped_and_pre_registered(name, entry_id, entry, root)
    problems += [f"{name}: {entry_id}: the noise seed is written {written}, with a leading zero, which YAML reads as another number"
                 for entry_id, written in seeds_with_a_leading_zero(path).items()]
    problems.extend(f"{name}: {problem}" for problem in later_counts(data, name)[1])
    if not lead:
        problems += combination_problems(path)
    for block, found in data.items():                        # the lead's word: a run again (4.5), a clearance (2h)
        for kind in (kind for kind in THE_LEADS_WORD if str(block).startswith(kind)):
            if name not in LEADS_PHASE_FILES:
                problems.append(f"{name}: {block}: {THE_LEADS_WORD[kind]['said']}, recorded in the lead's files only (phase-1.yaml to phase-4.yaml)")
            else:
                problems += [f"{name}: {problem}" for problem in _leads_word_problems(kind, str(block), found)]
    return problems


def test_count(paths) -> dict:
    """{"total", "by_file", "not_counted", "counted_by_a_later_entry"}: the program's count of tests
    tried; every entry left out of it, with the reason; and every entry whose count comes from a later
    dated block and not from its own field, as (entry id, count, the block)."""
    total, by_file, not_counted, later = 0, {}, [], []
    for path in paths:
        data, problem = _read(path)
        by_file[Path(path).name] = 0
        if problem:
            not_counted.append((Path(path).name, problem))
            continue
        given, _ = later_counts(data, Path(path).name)
        for block, _, entry in entries(data):
            if not isinstance(entry, dict) or not entry.get("id"):
                continue
            entry_id, tried = str(entry["id"]), entry.get("n_variants_tried")
            if _tool_block(block, Path(path).name):
                not_counted.append((entry_id, "a gate or a check of the tool, not a test of a signal"))
            elif entry.get(HARNESS_CHECK) is True:
                not_counted.append((entry_id, "a harness check, not a test of a signal: outside the FDR family (PROGRAM.md Section 6.4)"))
            elif _is_count(tried):
                total += tried
                by_file[Path(path).name] += tried
            elif entry_id in given:
                count, where = given[entry_id]
                total += count
                by_file[Path(path).name] += count
                later.append((entry_id, count, where))
            elif tried is not None:
                not_counted.append((entry_id, f"its count is text, not a number: {str(tried)!r}"))
            elif _status(entry) == "tested":
                not_counted.append((entry_id, "tested, with no count"))
            else:
                not_counted.append((entry_id, "no count"))
    return {"total": total, "by_file": by_file, "not_counted": not_counted, "counted_by_a_later_entry": later}


def check_all(folder) -> dict:
    """Every <workstream>.yaml in the registry folder: {"files", "entries", "problems", "test_count"}."""
    paths = sorted(Path(folder).glob("*.yaml"))
    problems = [problem for path in paths for problem in check_file(path)]
    ids: dict[str, str] = {}
    seeds: dict[int, list[str]] = {}
    n_entries = 0
    for path in paths:
        data, _ = _read(path)
        for _, _, entry in entries(data or {}):
            if isinstance(entry, dict) and entry.get("id"):
                n_entries += 1
                if str(entry["id"]) in ids:
                    problems.append(f"{path.name}: {entry['id']}: the id is also in {ids[str(entry['id'])]}")
                ids[str(entry["id"])] = path.name
                if _whole(entry.get("noise_seed")):
                    seeds.setdefault(entry["noise_seed"], []).append(f"{entry['id']} ({path.name})")
    problems += [f"the noise seed {seed} is registered by more than one entry: {', '.join(who)}" for seed, who in seeds.items() if len(who) > 1]
    return {"files": len(paths), "entries": n_entries, "problems": problems, "test_count": test_count(paths)}
