# The delta check, part 5: a workstream's first steps, rehearsed to the letter

Written 18 Dec 2026, 6:32pm NZ (from the clock), by part 5's subagent. Markdown only; the throwaway
worktree is removed by the lead after checking it, so every file made there is copied in full below.

**Bottom line.** The rehearsal got through every step it was meant to: the entry was registered and
committed, the made-up feature and its test were written test-first and committed, the scans passed,
and the Config was made with the skill's exact call for the S&P 500 (101 months, 2016-01 to 2024-05,
purpose "new_feature"). Evaluate was never called. Three commits, none refused by the hook. The words
failed in one place that stops a script outright (no document says how a workstream script imports the
lab), and the hook ran past the owner's three minutes at two of the three commits. The rest are unclear or
stale words that cost time but stop nothing.

Facts of the rehearsal, not findings:
- The throwaway branch `research/ws-99-rehearsal` was started from `fd650ce`, standing in for "main
  after the Phase 1 merge" (prompt 11.2), since the merge has not happened. Worktree made 6:14pm.
- The session was a subagent. It cannot run `/mcp` and cannot invoke the skill; it read
  `.claude/skills/evaluate-factor/SKILL.md` as a file.
- Every command ran from the throwaway worktree. `RESEARCH_DATA_ROOT` was set on the command line to
  the main folder's `research/data` for the Config script only.

## A. The reading list and the paragraphs before step 0

Prompt 11.2 (`research/PROGRAM.md` 565-581), with XX = 99, name "rehearsal".

| Item | The words | Exists | Matches what the prompt says | Mark |
|---|---|---|---|---|
| 1 | "research/RULES.md" | yes, 311 lines | yes | clear |
| 2 | "research/HANDOFF.md, all of it" | yes, 367 lines | It is the lead's Phase 1 hand-over: its starter prompt (326-366) is the lead's, and nothing in it is addressed to a workstream | unclear (5.8) |
| 3 | "research/workstreams/ws_XX/HANDOFF.md and LOG.md ... if your workstream has them yet" | no (none yet, as expected) | yes | clear |
| 4 | "Section 3 ... Section 6 ... your workstream's part of Section 7, Section 8 ... and Section 9. Search for each heading" | all found by heading search (54, 125, 234, 375, 412) | yes; Section 7 has no WS-99 part (expected for a made-up one) | clear |
| 5 | "research/reports/01-factor-lab.md: "In plain words", "Bottom line" and "For Phase 2"" | yes: Sections 0 (17), 1 (45), 10 (439) | Section 10 contradicts itself (5.4) | wrong (stale) |
| 6 | "research/literature/methods.md and research/literature/<ws-XX-name>.md" | `methods.md` yes; for WS-99 none (expected). Real files are `ws-01-valuation.md` to `ws-15-portfolio.md`, e.g. WS-06's is `ws-06-price.md` | the name is a topic word, not the workstream's name in prompt 11.2's sense | unclear, low (5.7) |

The paragraphs before step 0:
- "Work in a git worktree on branch research/ws-XX-<name>, started from main after the Phase 1 merge"
  (`PROGRAM.md` 579-580). Where the worktree goes is not said for a workstream; the only path in
  `RULES.md` (11-12) is Phase 1's. Mark: unclear, low (5.11). The rehearsal used `.claude/worktrees/`.
- "Write only inside the paths Section 9 lists" (580-581): Section 9's list (`PROGRAM.md` 415-421) is
  clear. Its last item, `research/requests/`, does not exist and no document gives a request's form.
  Mark: unclear, low (5.10).
- The three rules, the locks and pulls (583-609): clear. The seed rule names the one taken number
  (8,122,026) and the range; the rehearsal's seed 99000101 is in WS-99's range.
- What a careful reader would have asked the lead: "Is research/HANDOFF.md, as it stands, meant for me,
  or will it be replaced at the merge with one for the workstreams?" and "Section 10 of report 01 says
  the skill is not saved: which is it?"

## B. Step 0, steps 1 and 2

- "Run /mcp and check the skills list" (`PROGRAM.md` 611): not possible for a subagent. Noted as a
  fact. In THIS session's own lists: the `evaluate-factor` skill was not listed, although the file is
  in the working copy; none of the three market-data connectors Section 9A.3 names (Alpha Vantage, FMP,
  Financial Datasets) appeared. Section 9A (438) says what to do when a connector is missing ("say so
  and fall back"); nothing says what to do when the skill itself is not listed (read the file). Mark:
  unclear, low (5.9).
- "within the limits in research/data/LIMITS.md" (612): the file exists (its headings at 1, 13, 32,
  41, 50, 63, 99, 109, 166, including "Connectors"). Clear.
- Steps 1 and 2 (literature, brainstorm): not done. Nothing missing for a real workstream: each of
  WS-01 to WS-15 has its literature file. Section 7 says "brainstorm at least 10 more" (238) and prompt
  step 2 says "add at least 10 of your own" (618): they agree.

## C. Step 3: register, and commit (the hook)

The words followed:
- Prompt step 3 (`PROGRAM.md` 619-621): "Register the ones worth testing in
  research/registry/ws_XX.yaml, each with its predicted sign, its tier (A or B) and its noise seed,
  BEFORE computing any result."
- Skill step 1 (`SKILL.md` 14-35): the template, filled in only where it asks. "Write the seed with no
  leading zero" (18-20). Tier B ("our own idea"), so `reference: none` as the template line says
  ("for tier B none").
- Then commit: "the hook is the check" (`SKILL.md` 36; `RULES.md` 80-87, 231-241). One commit a command.

What was written, `research/registry/ws_99.yaml` in the throwaway worktree:

```yaml
workstream: ws-99
registered_on: 2026-12-18
registered_by: WS-99 rehearsal session
questions:
  - id: WS99-TICKER-RANK
    name: alphabetical rank of the ticker
    hypothesis: a made-up feature for a rehearsal; the alphabetical rank of the ticker predicts nothing, and the sign is written only because the template asks for one
    tier: B
    reference: none
    predicted_sign: 1
    noise_seed: 99000101
    status: pre-registered
    n_variants_tried: 1
    result: not run
```

Typed: `git add research/registry/ws_99.yaml`, then
`git commit -m "WS-99 rehearsal: register WS99-TICKER-RANK, a made-up entry, before any number"`.

What happened: accepted, commit `0e4a26d`, 6:15:33pm to 6:18:32pm (179 s by the clock). The hook's
last line: **"2202 passed, 3 skipped, 22 warnings in 176.11s (0:02:56)"**. No FAILED or ERROR line.
The hook's registry check reads the real registry folder at every commit
(`tests/research/test_lab_registry.py` 344-358, `registry.check_all`), so the entry, filled to the
letter of the template, was read and found to have no problem.

Marks: the template, clear. Two small things:
- The template's first line is `workstream: ws-XX` (hyphen) in a file named `ws_XX.yaml` (underscore).
  Filled as written; passed. Mark: unclear, low (5.6).
- `registered_by: the session that registers it`: what to write is left to the session. Clear enough.

A careful reader would have asked: "Which seeds are already used, so I can choose one that no entry has
used?" The prompt names the one taken number; the hook's registry check (above) is what would catch a
shared seed. Not probed (part 1's work).

## D. Step 4, first half: the feature, its test, the scans, the commit

The words followed:
- Skill step 3 (`SKILL.md` 51-55): "Write the feature as research.lab.features.interface.Feature with
  its Label (id, workstream, inputs, lag_rule, expected_sign, literature_ref). The Label's id and sign
  are the entry's. The feature reads only the view it is handed."
- Skill step 4 (56): "Test first, and see the test fail." `RULES.md` 76-77: "use an empty stub where a
  test would otherwise fail only for want of the module".
- Section 9 (`PROGRAM.md` 416, 420): the feature in `research/lab/features/ws_XX/`, its tests in
  `tests/research/ws_XX/`.
- The interface's own docstrings (`research/lab/features/interface.py`): `Label` (31-48), `Feature`
  (51-65), `Panel` (88-111: "months the months to score (research.lab.calendar.Month: label, as_of,
  entry)"), `View` (129-174). The test needed `research.lab.calendar.Month` (`calendar.py` 42-46),
  which the Panel docstring names.

Where the words do not say how (5.5, 5.6): the skill does not say how a feature is tested (how to make a
View to hand it), what the Label's `workstream` is written as, or what `inputs` holds for a feature
that reads only the month's names (the Label refuses an empty `inputs`, `interface.py` 45-46). Neither
folder is said to need an `__init__.py`; both worked without one.

The sequence:
1. The test written first (below). Run: `python -m pytest tests/research/ws_99 -q -p no:cacheprovider`
   gave `ModuleNotFoundError: No module named 'research.lab.features.ws_99'` at collection,
   "1 error in 1.75s".
2. A stub module (a compute that returns an empty Series, the Label filled) so the test fails for want
   of the feature, not the module: "FAILED
   tests/research/ws_99/test_ws99_ticker_rank.py::test_the_value_is_the_alphabetical_rank_of_the_ticker_and_a_past_names_tag_is_left_out",
   "1 failed, 3 passed in 1.44s".
3. The feature written (below). Own folder: "4 passed in 0.95s".
4. THE SCANS: `python -m pytest tests/research/test_lab_rule_scan.py tests/research/test_lab_script_scan.py -q -p no:cacheprovider`:
   **"98 passed in 24.13s"** (6:19:54pm to 6:20:20pm). The feature scan reads every `.py` under
   `research/lab/features/`, sub-folders too (`research/lab/rule_scan.py` 377-380), so it read this one.
5. Commit: `git add` of the two files, then
   `git commit -m "WS-99 rehearsal: the made-up feature WS99-TICKER-RANK and its test (test first, seen to fail)"`.
   Accepted, commit `6c081c4`, 6:20:31pm to 6:25:23pm (292 s by the clock). The hook's last line:
   **"2206 passed, 3 skipped, 22 warnings in 287.24s (0:04:47)"**. No FAILED or ERROR line. Over the owner's
   three minutes (5.2).

`research/lab/features/ws_99/ticker_rank.py` as committed:

```python
"""WS-99 rehearsal: WS99-TICKER-RANK, the alphabetical rank of the ticker. A made-up feature that predicts
nothing; it reads only the month's names that the view hands it (view.keys()), nothing else."""
import pandas as pd

from research.lab.features.interface import Feature, Label

LABEL = Label(id="WS99-TICKER-RANK", workstream="ws-99", inputs=("the month's names (view.keys())",),
              lag_rule="none needed: the month's names are known on the as-of day", expected_sign=1,
              literature_ref="none (tier B, a made-up feature for a rehearsal)")


def _ticker(key: str) -> str:
    """The ticker of a key: a past name's key is "<TICKER>@<...>"."""
    return key.split("@", 1)[0]


def compute(view, as_of):
    keys = view.keys()
    if not keys:
        return pd.Series(dtype=float)
    tickers = pd.Series({key: _ticker(key) for key in keys})
    return tickers.rank(method="min").astype(float)


FEATURE = Feature(label=LABEL, compute=compute)
```

The stub it replaced (step 2 above; not committed):

```python
"""WS-99 rehearsal: WS99-TICKER-RANK. A stub, so the test fails for want of the feature, not the module."""
import pandas as pd

from research.lab.features.interface import Feature, Label

LABEL = Label(id="WS99-TICKER-RANK", workstream="ws-99", inputs=("the month's names",), lag_rule="stub",
              expected_sign=1, literature_ref="none")


def compute(view, as_of):
    return pd.Series(dtype=float)


FEATURE = Feature(label=LABEL, compute=compute)
```

`tests/research/ws_99/test_ws99_ticker_rank.py` as committed:

```python
"""WS-99 rehearsal: the made-up feature WS99-TICKER-RANK, the alphabetical rank of the ticker.

It reads nothing but the month's names, so the test hands it a panel whose source is never asked for a name.
"""
from datetime import date

import pandas as pd
import pytest

from research.lab.calendar import Month
from research.lab.features.interface import Feature, Panel
from research.lab.features.ws_99.ticker_rank import FEATURE


class _NoSource:
    def name(self, key, as_of, entry):
        raise AssertionError("the feature must read nothing: it asked the source for " + key)


def _view(keys):
    month = Month(label="2020-03", as_of=date(2020, 2, 28), entry=date(2020, 3, 2))
    panel = Panel(_NoSource(), [month], {"2020-03": keys}, universe="sp500")
    return panel.at(month.as_of)


def test_the_feature_is_a_feature_with_the_entrys_id_and_sign():
    assert isinstance(FEATURE, Feature)
    assert FEATURE.label.id == "WS99-TICKER-RANK"
    assert FEATURE.label.expected_sign == 1


def test_the_value_is_the_alphabetical_rank_of_the_ticker_and_a_past_names_tag_is_left_out():
    got = FEATURE.values(_view(["MSFT", "AAPL", "ZTS@2019-05-01"]))

    assert isinstance(got, pd.Series)
    assert got.to_dict() == {"AAPL": 1.0, "MSFT": 2.0, "ZTS@2019-05-01": 3.0}


def test_an_empty_month_gives_an_empty_series():
    got = FEATURE.values(_view([]))

    assert isinstance(got, pd.Series) and got.empty


def test_the_feature_reads_no_name():
    FEATURE.values(_view(["B", "A"]))     # _NoSource raises if the feature asks for a name
```

(The test's "ZTS@2019-05-01" key is made up in the form the interface docstring gives, "<TICKER>@<...>".)

## E. The Config, as the skill's step 6 says

The words followed:
- Skill step 6 (`SKILL.md` 73-76): `settings = research.lab.run_settings.for_index(index)`;
  `config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())`.
  "Pass no seed, no tier and no tier_b by hand, and nothing else" (81).
- Where a script goes: Section 9 (`PROGRAM.md` 417), `research/workstreams/ws_XX/`, "its scripts".
- How a script starts: `RULES.md` 17-18, "Every research script starts on the scratch database:
  `guard.use_scratch()`"; the guard's own docstring (`research/lab0/guard.py` 9-13): "as the FIRST lines
  of every research script, before any `engine` or `db` import"; `RULES.md` 129-131 and 295-297 and
  skill step 5 (`SKILL.md` 59-62): inside `pull.no_network()`.
- `RULES.md` 19-20: "set `RESEARCH_DATA_ROOT` to the main folder's `research/data`".

What happened:
1. First try, as a script is named in every Phase 1 docstring:
   `python research/workstreams/ws_99/make_config.py` (with `RESEARCH_DATA_ROOT` set on the same
   command line). **Refused by Python**: "ModuleNotFoundError: No module named 'research'", at the
   script's line 7 (`from research.lab0 import guard`). No document says how a workstream script finds
   the lab. Phase 1's scripts each carry their own `sys.path` lines
   (`research/workstreams/phase-1/known_null_3_run.py` 68-72), which no document names. Mark:
   missing (5.1).
2. The smallest change that got through, with NO change to any file: run it as a module from the
   worktree's top, `python -m research.workstreams.ws_99.make_config`. 6:26:13pm, 15 s, exit 0:
   ```
   sp500: settings research.lab.run_settings.Settings; config research.lab.harness.Config
   config fields: panel, months, trading_days, purpose, load_name, horizons, sectors, market_caps, spy_closes, factor_days, factor_source, controls, no_return, step, min_names, registry, freeze, run, noise_seed, noise_blocks, noise_block, tier_b, tier_b_blocks, registry_folder, control_result, settings, refused_names, load_price_only
   purpose 'new_feature'; months 101, 2016-01 to 2024-05
   ```
   The call the skill writes made a Config with nothing refused. Mark for step 6's call: clear.
3. `guard.use_scratch()` with no argument, as `RULES.md` 18 writes it, points the app at the WORKTREE's
   own `research/data/scratch/lab.db` (`guard.py` 35, 48), not the data root's scratch file that
   Phase 1's scripts pass (`paths.scratch_db()`, `paths.py` 49-51; `known_null_3_run.py` 179). git
   ignores it (`.gitignore` 31, `research/data/**`), so the working copy stayed clean. Mark: unclear,
   low (5.3).
4. Committed (skill step 6: "Write the run script and commit it"):
   `git commit -m "WS-99 rehearsal: the Config script, step 6's call for the S&P 500; it stops before evaluate"`.
   Accepted, commit `3fea649`, 6:26:39pm to 6:31:17pm (278 s by the clock). The hook's last line:
   **"2206 passed, 3 skipped, 22 warnings in 275.10s (0:04:35)"**. No FAILED or ERROR line. The scans
   read the new script under `research/workstreams/` and passed it.

`research/workstreams/ws_99/make_config.py` as committed:

```python
"""WS-99 rehearsal: make the Config for WS99-TICKER-RANK in the S&P 500, as the evaluate-factor skill's step 6
writes it, and stop before evaluate. Prints what came back and its fields' names, not data. Makes no call.

Run from the working copy:
    RESEARCH_DATA_ROOT=<the main folder's research/data> python research/workstreams/ws_99/make_config.py
"""
from research.lab0 import guard

guard.use_scratch()

import dataclasses  # noqa: E402

import research.lab.run_settings  # noqa: E402
from research.lab import pull  # noqa: E402


def main(index: str = "sp500") -> int:
    settings = research.lab.run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature",
                             source=settings.source())
    # Stop here: research.lab.harness.evaluate is not called in a rehearsal.
    print(f"{index}: settings {type(settings).__module__}.{type(settings).__name__}; "
          f"config {type(config).__module__}.{type(config).__name__}")
    print("config fields: " + ", ".join(field.name for field in dataclasses.fields(config)))
    print(f"purpose {config.purpose!r}; months {len(config.months)}, {config.months[0].label} to {config.months[-1].label}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    with pull.no_network():          # this script makes no call
        raise SystemExit(main())
```

(Its docstring's run line is the one that fails, 5.1; it ran as `python -m research.workstreams.ws_99.make_config`.)

## F. Stopped before evaluate

`research.lab.harness.evaluate` was never called, imported by name or run in a test. No report was
written. Nothing before step 6 needed the harness.

## Findings, ranked by how much each could affect Phase 2

| # | Mark | Weight | In one line |
|---|---|---|---|
| 5.1 | missing | medium | No document says how a workstream script imports the lab; the plain `python research/workstreams/ws_XX/x.py` fails |
| 5.2 | unclear | medium | The hook ran 287 s and 275 s, past his three minutes; nothing tells a workstream what to do then |
| 5.3 | unclear | low-medium | "starts on the scratch database ... or runs inside no_network" (skill) against "every research script starts on the scratch database" (RULES); `use_scratch()` with no argument is another file than the lab's own |
| 5.4 | wrong (stale) | low-medium | Report 01, Section 10, says the skill "is not saved" and the prompt is the draft, under a note saying both are saved |
| 5.5 | unclear | low | Nothing says how to test a feature (how to make a View) |
| 5.6 | unclear | low | The Label's `workstream` and `inputs` for a names-only feature; `ws-XX` in a file `ws_XX.yaml` |
| 5.7 | unclear | low | "<ws-XX-name>.md": the files are named by topic (`ws-06-price.md`) |
| 5.8 | unclear | low | "research/HANDOFF.md, all of it" is the lead's Phase 1 hand-over |
| 5.9 | unclear | low | No word for a session whose skills list lacks `evaluate-factor` |
| 5.10 | missing | low | `research/requests/` does not exist and a request has no form |
| 5.11 | unclear | low | Where a workstream's worktree goes is not said |

## The throwaway worktree at the end

`git log --oneline fd650ce..research/ws-99-rehearsal`:

```
3fea649 WS-99 rehearsal: the Config script, step 6's call for the S&P 500; it stops before evaluate
6c081c4 WS-99 rehearsal: the made-up feature WS99-TICKER-RANK and its test (test first, seen to fail)
0e4a26d WS-99 rehearsal: register WS99-TICKER-RANK, a made-up entry, before any number
```

`git status --short` in the throwaway worktree: empty (clean). Ignored and not shown: the worktree's
own `research/data/scratch/` (made by `guard.use_scratch()`, 5.3).

The throwaway worktree and its branch are NOT removed: the lead checks them first and removes them.
