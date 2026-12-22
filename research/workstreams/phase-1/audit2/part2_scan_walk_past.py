"""The delta check, part 2 (the code changed since the audit, read for
regressions), item 9: is anything in the scans of research.lab.rule_scan
matched so loosely that a renamed variable, an alias or another way of
writing the same thing walks past? Written before it is run. Each case was
first found by reading rule_scan.py; this measures it.

HOW. A made-up tree of small files is written to a temporary folder outside
the repository, as tests/research/test_lab_rule_scan.py does, and each scan
is run on it. Nothing of the project is imported by the made-up files and
none of them is run: the scans read source only. No return, no price, no
registry. No call.

EACH CASE IS A PAIR. The PLAIN form, which the scan should name (the
control: it shows the scan works on this tree), and one or more OTHER forms
of the same thing. For each file: whether the scan named it.

  without_a_start, asks_for_bars_outside_no_network
      plain   a script with a run line, no start, that asks the engine for
              bars
      other   the same code at the top of a file with NO run line
      other   a script that calls no_network inside a function nothing
              calls, and asks for bars outside it
  passed_by_hand (a workstream's own folder)
      plain   purpose="existing_score"; settings.labs_own = True
      other   the purpose in a dict unpacked into the call
      other   a constant named NEW_FEATURE that holds another purpose
      other   the lab's own settings changed after they are made (their
              months, a name's stretches, the months with no return)
      other   labs_own set through setattr with the name built from two
              pieces
      other   the harness's working copy and the clean check replaced
  features_that_open (a workstream's feature module)
      plain   import os; from research.lab import prices
      other   the lab's price door reached through importlib, and through
              sys.modules
      other   a file read through a pandas reader the list does not hold,
              through numpy's memmap, and through a call got by getattr
  result_writes
      plain   open(OUT, "w") on a path in a results folder
      other   the same with the mode in a name
      other   the path made by a function

WHAT IS WRITTEN: for each file, the scan, whether it should be named by the
rule's words, and whether it was. A file that should be and was not is a
way past the scan. Nothing is judged beyond that.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part2_scan_walk_past.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

from research.lab import paths, pull, results, rule_scan  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part2_scan_walk_past.json"
MAIN = '\nif __name__ == "__main__":\n    main()\n'
WS = "research/workstreams/ws_06/"
FEATURES = "research/lab/features/ws_06/"
ASKS = "from engine import price_history\n"

# The engine and the lab, as the scan of 3.3 needs to find them (the shape tests/research/test_lab_rule_scan.py uses).
ENGINE = {"engine/__init__.py": "", "engine/price_history.py": "from engine import cache\n", "engine/cache.py": "",
          "research/__init__.py": "", "research/lab/__init__.py": "", "research/lab/prices.py": "", "research/lab0/__init__.py": ""}

# {file: (the scans it is put to, whether the rule's words name it, the text)}
STARTS = ("without_a_start", "asks_for_bars_outside_no_network")
CASES = {
    WS + "start_plain.py": (STARTS, True, ASKS + "def main():\n    price_history.get_history_df('AAA', None, None)\n" + MAIN),
    WS + "start_no_run_line.py": (STARTS, True, ASKS + "price_history.get_history_df('AAA', None, None)\n"),
    WS + "start_never_entered.py": (STARTS, True, ASKS + "from research.lab import pull\n\ndef unused():\n    with pull.no_network():\n        pass\n\n"
                                    "def main():\n    price_history.get_history_df('AAA', None, None)\n" + MAIN),
    WS + "hand_plain_purpose.py": (("passed_by_hand",), True, 'config = settings.config(months, purpose="existing_score")\n'),
    WS + "hand_plain_labs_own.py": (("passed_by_hand",), True, "settings.labs_own = True\n"),
    WS + "hand_purpose_unpacked.py": (("passed_by_hand",), True, 'given = {"purpose": "existing_score"}\ngot = returns.forward_return(name, day, 21, days, universe="sp500", **given)\n'),
    WS + "hand_purpose_named.py": (("passed_by_hand",), True, 'NEW_FEATURE = "existing_score"\ngot = returns.forward_return(name, day, 21, days, universe="sp500", purpose=NEW_FEATURE)\n'),
    WS + "hand_settings_changed.py": (("passed_by_hand",), True, "settings = run_settings.for_index('sp500')\nsettings.months = settings.months[12:]\n"
                                      "settings._stretches['AAA'] = made\nsettings.no_return = frozenset()\n"
                                      'config = settings.config(settings.months_in(), purpose="new_feature")\n'),
    WS + "hand_labs_own_built.py": (("passed_by_hand",), True, "settings = run_settings.read('sp500', **mine)\nsetattr(settings, 'labs' + '_own', True)\n"),
    WS + "hand_clean_check_replaced.py": (("passed_by_hand",), True, "harness.WORKING_COPY = elsewhere\nworking_copy.require_clean = lambda repo=None: '0' * 40\n"),
    FEATURES + "open_plain_os.py": (("features_that_open",), True, "import os\n"),
    FEATURES + "open_plain_prices.py": (("features_that_open",), True, "from research.lab import prices\n"),
    FEATURES + "open_importlib.py": (("features_that_open",), True, "import importlib\n\ndef compute(view, as_of):\n"
                                     "    prices = importlib.import_module('research.lab.prices')\n    return prices.stretches_for('AAA', prices.default_files())\n"),
    FEATURES + "open_sys_modules.py": (("features_that_open",), True, "import sys\n\ndef compute(view, as_of):\n"
                                       "    door = sys.modules['research.lab.returns']\n    return door.forward_return(view.name('AAA'), as_of, 21, [])\n"),
    FEATURES + "open_other_readers.py": (("features_that_open",), True, "import numpy as np\nimport pandas as pd\n\ndef compute(view, as_of):\n"
                                         "    one = pd.read_sql_query('select 1', 'sqlite:///x.db')\n    two = np.memmap('x.bin')\n"
                                         "    three = getattr(pd, 'read' + '_csv')('x.csv')\n    return one, two, three\n"),
    WS + "write_plain.py": (("result_writes",), True, 'from pathlib import Path\nOUT = Path(__file__).parent / "results" / "x.json"\n'
                            'def main():\n    open(OUT, "w").write("{}")\n' + MAIN),
    WS + "write_mode_in_a_name.py": (("result_writes",), True, 'from pathlib import Path\nOUT = Path(__file__).parent / "results" / "x.json"\nMODE = "w"\n'
                                     "def main():\n    open(OUT, MODE).write('{}')\n" + MAIN),
    WS + "write_path_from_a_function.py": (("result_writes",), True, 'from pathlib import Path\ndef out():\n    return Path(__file__).parent / "results" / "x.json"\n'
                                           "def main():\n    out().write_text('{}')\n" + MAIN),
}
PLAIN = ("start_plain", "hand_plain_purpose", "hand_plain_labs_own", "open_plain_os", "open_plain_prices", "write_plain")


def main() -> int:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = {"what_this_is": "the scans of research.lab.rule_scan run on a made-up tree in a temporary folder: for each made-up file, whether "
                           "the scan named it. The plain forms are the control; the others are other ways of writing the same thing",
           "rule": "this script's docstring, written before the run", "working_copy_commit": commit,
           "run_at_nz": datetime.now(ZoneInfo("Pacific/Auckland")).strftime("%Y-%m-%d %H:%M:%S"), "files": {}}
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, text in {**ENGINE, **{name: text for name, (_, _, text) in CASES.items()}}.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        named = {scan: set(getattr(rule_scan, scan)(root)) for scan in sorted({scan for scans, _, _ in CASES.values() for scan in scans})}
        said = {scan: dict(getattr(rule_scan, scan)(root)) if isinstance(getattr(rule_scan, scan)(root), dict) else None for scan in named}
    for name, (scans, should, text) in CASES.items():
        short = name.rsplit("/", 1)[1][:-3]
        out["files"][short] = {"where": name.rsplit("/", 1)[0], "the_plain_form": short in PLAIN, "by_the_rules_words_it_should_be_named": should,
                               "text": text,
                               "named_by": {scan: name in named[scan] for scan in scans},
                               "what_the_scan_said": {scan: (said[scan] or {}).get(name) for scan in scans if said[scan] is not None}}
    walked = sorted(f"{short}: {scan}" for short, one in out["files"].items() for scan, was in one["named_by"].items()
                    if one["by_the_rules_words_it_should_be_named"] and not was)
    out["the_plain_forms_are_all_named"] = all(all(one["named_by"].values()) for one in out["files"].values() if one["the_plain_form"])
    out["walked_past"] = walked
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for short, one in out["files"].items():
        print(f"   {short}: {one['named_by']}")
    print(f"   the plain forms are all named: {out['the_plain_forms_are_all_named']} | walked past: {len(walked)} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
