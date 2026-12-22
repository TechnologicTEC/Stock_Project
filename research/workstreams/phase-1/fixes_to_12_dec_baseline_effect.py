"""The 2021-26 baseline measured again after the fixes of 12 Dec 2026, beside
Phase 0's numbers. (The hand-over of 11 Dec, "After his go, in order", step
3: "Measure the baseline again if a fix reaches 2021-26
(spin_off_days_baseline_effect.py is the pattern)".) Written and committed
before it is run. NOTHING IS WRITTEN BACK to a Phase 0 file; the figures are
reported BESIDE Phase 0's and not in their place.

IT IS spin_off_days_baseline_effect.py's OWN main(), which measured the
fixes of 10 and 11 Dec on 11 Dec (its result,
results/spin_off_days_baseline_effect.json, is not touched), run on the
lab's tables as they stand after the fixes of 12 Dec, with a result file of
its own. Its rules are that script's docstring, word for word. What is
different, because the tables are:

  PART 1, MOMENTUM. The days are every row of spin_offs_in_no_list.csv ruled
  "spin-off factor" and dated from July 2021: DT Midstream's, the 15 of 11
  Dec, and the 7 of 2021-26 whose closes were pulled on 12 Dec (BFH, EXC,
  POST, T, DHR, FLEX, BDX). GE's day of 2019 is before the window. The
  table of the result that holds every such day's rows re-scored is named
  for what it holds here: "with_every_spin_off_days_rows_re_scored_too".

  BFH IS A PAST MEMBER OF PHASE 0's LISTS (it left the S&P 400 in October
  2022), and that script reads a current member's inputs only. So BFH's
  rows whose momentum looks back over 8 November 2021 are NOT re-scored:
  they keep their saved scores in every table but the last, where they are
  LEFT OUT, so that the size of what they carry is seen. Said plainly with
  the result. Their returns are a part of part 2 like any other key's.

  PART 2, RETURNS. The days are the spin-off days above and every row of
  dividends_of_another_company.csv, which now holds COR's 24 days and DOC's
  33 beside BNY's 122. "Without" is what it was: the door on the tables as
  they stood on the morning of 11 Dec. MAC's day of 2020 is before the
  window.

  PART 3. As it was: the S&P 400's rows under COR and DOC left out.

Scores and returns are read only for months entered from 1 September 2021.
No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/fixes_to_12_dec_baseline_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import spin_off_days_baseline_effect as base  # noqa: E402  (starts on the scratch database; its main() is run on today's tables)

from research.lab import pull  # noqa: E402

base.OUT = base.HERE / "results" / "fixes_to_12_dec_baseline_effect.json"
base.LABEL_DAYS = "with_every_spin_off_days_rows_re_scored_too"
base.COUNT_LABEL_DAYS = "every_spin_off_day_from_july_2021"
base.WHAT_THIS_IS = ("the 2021-26 baseline from Phase 0's saved panels, with the rows and returns the fixes of 10, 11 and 12 Dec change "
                     "replaced; reported beside Phase 0's numbers and not in their place")
base.PAST_MEMBERS_NOT_RE_SCORED = ("BFH",)


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(base.main())
