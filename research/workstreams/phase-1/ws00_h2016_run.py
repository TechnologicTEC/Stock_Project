"""WS00-H2016: THE ONE-TIME 2016-2021 TEST OF THE EXISTING SCORE. THE RUN SCRIPT.

IT RUNS ONCE, ON THE OWNER'S GO, AND NOT BEFORE. Written and committed on 8 Dec
2026 and NOT RUN. The registration is research/registry/ws-00.yaml,
WS00-H2016, with every amendment recorded under it before the run; the rules
are research/lab/h2016.py (tested). Where the registered words leave
something open, what this script does is THE LEAD'S READING, each recorded
under WS00-H2016 (the_leads_readings_and_the_comparison_10_dec) for the owner to
overrule before the run.

    python research/workstreams/phase-1/ws00_h2016_run.py
        THE PLAN. Prints every correction this run uses, the months that
        count at each hold from the calendar alone, and the noise seed. It
        reads no price, no score and no return. Safe at any time.
    python research/workstreams/phase-1/ws00_h2016_run.py --smoke gates --folder <a folder>
    python research/workstreams/phase-1/ws00_h2016_run.py --smoke run --folder <the same folder>
        THE SMOKE: THE SAME PATH ON MONTHS ENTERED FROM OCTOBER 2021, which
        are not locked for the existing score, with a throwaway seed (1) and
        six noise features. It is there to find a fault in the script before
        the one run is made. IT IS TWO COMMANDS, AS THE REAL RUN IS (the owner, 10
        Dec 2026): the first is stage 1 and writes the gates file and the
        scores into the folder; the second is stage 2 in a NEW process, on a
        World made new, and has nothing of the first but those files. Both
        run the lines of code the real stages run (do_gates, do_run). The
        folder is outside the working copy and outside the data folder. IT
        SHOWS NO FIGURE AND WRITES NO FIGURE OF THE TEST: its stage 2 makes
        its result, checks that it can be written, and writes nothing.
        WHY TWO COMMANDS. Until 10 Dec 2026 the smoke ran both stages on one
        World in one process. Stage 2 of the real run then stopped at its
        data check: it asked its World for something only stage 1's scoring
        had set, and the smoke's stage 2 had found it left behind in memory.
    python research/workstreams/phase-1/ws00_h2016_run.py --go gates
        ONLY ON THE OWNER'S GO. Stage 1, the checks that read no return: the
        scores, the entry prices, the two gates, the comparability check and
        the coverage tables. Writes results/ws00_h2016_gates.json and the
        scores, and STOPS. (Plan, Step 4: "The no-return checks, then STOP;
        the owner's go; one run".)
    python research/workstreams/phase-1/ws00_h2016_run.py --go run
        ONLY ON THE OWNER'S GO. Stage 2, the returns and every figure, on the
        months and scores stage 1 fixed. Writes results/ws00_h2016.json. A
        result is never written over, and the lab's lock refuses a second
        run once a result is recorded in the registry.
    Set RESEARCH_DATA_ROOT to the data folder. No call is made: every stage
    is inside research.lab.pull.no_network().
    AN UNCLEAN WORKING COPY IS REFUSED (the owner, 10 Dec 2026): each stage stops
    if git shows any change or any untracked file, and writes the commit it
    ran from into its result. Stage 1's commit is tagged locally and the tag
    is never pushed. THE TAG IS research/ws00-h2016-run-2 (the owner, 10 Dec 2026,
    that night): research/ws00-h2016-run stays on the commit of the first
    attempt, whose stage 2 stopped with an error before any result. Stage 2
    also stops if anything but a record or a result file differs between
    stage 1's commit and its own, so the tag names the code both stages ran.

WHAT STAGE 2 TAKES FROM STAGE 1: TAKEN_FROM_STAGE_1 below, and nothing else.
The two stages are two processes. Stage 2 makes its own World from the data
and the tables, and reads the gates file and the scores stage 1 wrote.

WHAT IS TESTED (what_is_tested, grid_and_returns). The existing four-factor
composite, by the engine's own reconstruction at the pinned commit, on every
COMPANY that was an index member on the date, with the market cap corrected
by the WS00-S1 rule (Phase 0's market cap, the split scaling fixed). Grid M:
scored on the last trading day of a month, entered at the close of the first
trading day of the next, held 21 trading days, total return from the fully
adjusted series, the WS00-U4 rule for a name that stops trading inside the
hold. S&P 500 and S&P 400 apart, never pooled.

THE ORDER, as registered.
  STAGE 1, NO RETURN IS READ.
    The months: entered from January 2016, the whole 21-day hold ended
      before the index's stored window starts (1 Sep 2021; 28 Jul 2021).
    The scores: every member company and every name of today's list, one
      scoring run a month, through the lab's loader (research.lab.loader.Lab)
      and the wrapped engine (research.lab.features.existing.score_names,
      market cap "phase0 fixed").
    Gate 1, membership: the company count within 5 of 500, within 12 of 400.
    Gate 2, coverage: at least 90% of the companies have a composite score
      and an entry price. A month that fails either gate is listed and left
      out. THE WINDOW'S FIRST MONTH is the first that passes both gates: a
      month that fails before it is listed, is not in the window and does
      not count; every month from the first onward counts, failures
      included (the owner, 10 Dec 2026). More than a fifth of the window's months
      out: "not reliable", and then NO NUMBER of that index is shown: the
      words and why are printed and its figures are kept in the result file
      under that label (the owner, 10 Dec 2026).
    The comparability check: valuation coverage (under 60% fails); momentum
      missing for more than 20% of the scored names in more than 20% of the
      months (fails). MISSING IS "NO TWELVE-MONTH MOMENTUM": fewer than 253
      bars handed to the engine (the owner, 10 Dec 2026); the count by "no
      momentum score at all" is shown beside it and judges nothing. A
      failure labels the index's main result "not comparable to the
      baseline".
    Coverage per factor, per month and per sector, whatever the gates say.
  STAGE 2, THE RETURNS.
    THE PRIMARY TEST, ONE AN INDEX, THE ONLY VERDICT: the composite's mean
      rank IC and its t at 21 trading days on the months that pass the
      gates, held to BOTH bars: the exact Student's t at the dates less one,
      and the |t| that 5% of 4,000 sticky noise features are beyond on the
      same names, months and returns. The noise is drawn here, inside the
      one run, from the seed [20162021, 500 or 400, block], blocks 0 to 9.
      Reported: both bars, the t, the share of the noise beyond the t and
      beyond the Student's bar, and the verdict in the three sentences the owner
      fixed in the registry before the run (10 Dec 2026): "the composite
      worked in 2016-2021 (supporting evidence, not a clean holdout)"; "not
      shown in 2016-2021"; "the composite worked the wrong way in
      2016-2021".
    THE SECONDARY TESTS, each FIGURES WITH ITS t AND ITS STUDENT'S BAR, NO
      VERDICT (the owner, 8 Dec 2026, that night, and 10 Dec: one t a figure, the
      ordinary t at 21 trading days and the fixed offset's at 63 and 126; no
      Newey-West or platform t), each bar registered for it shown beside
      its t:
      (a) each factor alone (the bar shown: 5% shared between the four);
      (b) valuation alone; (c) the composite sector-neutral; (d) the
      platform version (today's list, the engine's market cap, price-only
      returns); (e) 63 and 126 trading days on the fixed offset with the
      other offsets beside it, and 252 trading days as figures only; (f) the
      names with all four factors; (g) the failure sensitivity runs at -30%
      and -100%, at every hold; and two added by the owner on 10 Dec 2026 before
      the run, each a figure with no verdict: (h) the composite on the
      months entered from February 2017, where every name has a full year
      of bars; (i) the composite against PRICE-ONLY returns, beside the
      primary's figure.
    THE DATA CHECK (returns_series_confirmed): the total return built from
      the closes as traded and the events, beside the adjusted-series return
      of every member hold of the main test. Not a second test.

EVERY CORRECTION THIS RUN USES is in CORRECTIONS below, each with the entry
of the registry it is recorded under and the table or code that applies it.
The run stamps every table it reads (rows and a hash) into its result, and
stage 2 stops if a table has changed since stage 1.

WHAT IS SAID WITH THE RESULT, whatever it is: SAID_WITH_THE_RESULT below.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates_script  # noqa: E402  (starts on the scratch database and names the price source)
import failure_check_reach as reach  # noqa: E402  (the days-only reading of a hold: which stretch it ends on)
import failures_exe_civi as logs  # noqa: E402  (the two change logs as logged, and how a removal reads)

import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener, universe  # noqa: E402
from research.lab import calendar, double_dividends, engine_pin, event_returns, h2016, loader, locks, paths, placebo, prices, pull, results  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import returns, split_lists, stats, working_copy  # noqa: E402
from research.lab.features import existing  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest, past_prices  # noqa: E402
from research.lab0 import identity as phase0_identity  # noqa: E402
from research.lab0 import membership as phase0_membership  # noqa: E402
from research.lab0 import sectors as phase0_sectors  # noqa: E402

ASKED = h2016.asked(sys.argv[1:])                # the plan, a stage of the test, one command of the smoke, or words not known (a stop)
SMOKE = ASKED["mode"] == "smoke"

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "ws00_h2016.json"
OUT_GATES = HERE / "results" / "ws00_h2016_gates.json"
INDEXES = ("sp500", "sp400")
PURPOSE = "h2016"
TAG = "research/ws00-h2016-run-2"                # the local tag on the commit stage 1 is run from; never pushed (the owner, 10 Dec 2026).
                                                 # research/ws00-h2016-run stays on the commit of the first attempt (1c8cc0b)

# EVERYTHING STAGE 2 TAKES FROM STAGE 1 (the owner, 10 Dec 2026: "list everything stage 2 takes from stage 1, and show each is in
# those two files"). The two stages are two processes: stage 2 has a World it makes itself, from the data and the tables,
# and the files below. do_run checks that each named part is there before anything is run, in the smoke as in the real run.
TAKEN_FROM_STAGE_1 = {
    "the gates file (results/ws00_h2016_gates.json)": {
        "tables": "every table's hash as stage 1 read it: stage 2 stops if one has changed",
        "run": "the engine's tree stage 1 ran on (run.engine_tree: stage 2 stops if it has changed); the whole is copied into the result",
        "commit": "stage 1's commit: stage 2 stops if code or a table differs from it, or the tag is not on it; copied into the result",
        "scores_files": "each scores file's hash (scores_files.<index>.sha256): stage 2 stops if a file is not the one stage 1 wrote",
        "corrections": "the list of corrections, copied into the result",
        "recorded_and_not_applied": "copied into the result",
        "indexes": "for each index: gates (passing, first_month and reliable; failing and months_in_the_window say why an index is not "
                   "reliable), comparability_check.passes, and sector_source_of_the_scored_member_rows (copied into the result)",
    },
    "the scores, one file an index (panels/phase1/ws00_h2016_scores_<index>.parquet)": {
        "columns": ("month", "entry", "key", "member", "today", "status", "sector_bucket", "score", "score_corrected",
                    *h2016.FACTOR_COLUMNS.values()),
    },
}
PARTS_OF_AN_INDEX = {"gates": ("passing", "first_month", "reliable", "failing", "months_in_the_window"), "comparability_check": ("passes",),
                     "sector_source_of_the_scored_member_rows": ()}
MARKET_CAP = "phase0 fixed"                     # split_scaling_fixed: Phase 0's market cap with the split scaling fixed
SNAPSHOT = "2026-12-02"                          # the platform's profiles, as Phase 0 read them
DIVIDENDS = "cash_dividends_2016-01-01_to_2026-11-30.json"
FIRST_MONTH = "2016-01"
BLOCKS, BLOCK = placebo.BLOCKS, placebo.BLOCK    # 4,000 sticky noise features, in ten blocks of 400
ON_TOP = 0.01                                    # the data check's allowance on top of rounding, in points (event_returns_check.py)
SMOKE_MONTHS = ("2021-10", "2023-03")            # months that are not locked for the existing score; March 2023 holds two bank failures,
                                                 # so that the failure sensitivity path is walked with rows in it
SMOKE_STORED_START = date(2100, 1, 1)
SMOKE_SEED, SMOKE_BLOCKS, SMOKE_BLOCK = 1, 2, 3
say = gates_script.say

# Every correction this run uses: (the entry under WS00-H2016, what it is, what applies it, the tables it reads).
CORRECTIONS = (
    ("company_numbers_corrected",
     "the corrected mapping from a name to its SEC company number: 21 earlier companies found, 11 predecessors; a month scored before "
     "today's number first reported uses the earlier company's",
     "research.lab.company_numbers.number_for, by research.lab.loader.Lab", ("earlier_numbers.csv", "predecessors.csv")),
    ("company_numbers_corrected (the later rulings of 5 Dec)",
     "an earlier company's filings are carried across a change of number where its filing shows a holding-company reorganisation or the "
     "earlier company as the accounting acquirer: 13 of 31 changes",
     "research.lab.company_numbers.filings_for and facts_together", ("carried_on.csv",)),
    ("bkh_and_nwe_given_their_company_numbers_8_dec", "BKH and NorthWestern Corp given their company numbers (127 member months of the S&P 400)",
     "the same list and function", ("earlier_numbers.csv",)),
    ("split_scaling_fixed", "a split the share count already stands on is not applied a second time",
     "research.lab.market_cap.phase0_correction_fixed, by research.lab.features.existing.score_names(market_cap='phase0 fixed')", ()),
    ("split_lists_corrected (1) and (i)",
     "what scales a share count: a spin-off's, a merger's, a bankruptcy's or a data error's listed factor scales no count; RRD, Hilton and "
     "DuPont scale by the split's own one for three; Silgan's two for one is added; three splits of 2015 (GPN, EW, ROST) are added",
     "research.lab.prices.share_splits", ("split_list_fixes.csv",)),
    ("split_lists_corrected (2), spin_offs_take_the_engines_factor_8_dec, seven_more_spin_offs_take_the_engines_factor_8_dec_night",
     "the price series on the day of a spin-off: the listed factor out and the engine's own factor in, for the 35 rows whose terms and close "
     "are cited and checked; CMD's false factor out; Silgan's split in; no return across Ingersoll Rand's, Johnson Controls', Arconic's and "
     "SW's days",
     "research.lab.prices.price_changes, applied by stretches_for to the fully adjusted closes (returns) and to the split-adjusted closes "
     "(momentum)",
     ("split_list_fixes.csv", "results/spin_off_first_closes.json", "results/spin_off_as_is_first_closes.json",
      "results/spin_off_closes_by_rule.json", "results/spin_off_closes_by_changed_rule.json")),
    ("rulings_before_stage_1_10_dec (c), varex_and_dt_midstream_take_the_engines_factor_10_dec",
     "two spin-offs that no list of the price files holds, Varian's of 30 January 2017 (Varex) and DTE's of 1 July 2021 (DT Midstream): the "
     "engine's factor into both series, and the step Alpaca's own adjusted series carries taken out of the fully adjusted one. Technip Energies' "
     "day (TechnipFMC, 16 February 2021) is in the table and left as it is",
     "research.lab.prices.no_list_changes, applied by stretches_for to the split-adjusted closes (momentum) and to the fully adjusted closes "
     "(returns)", ("spin_offs_in_no_list.csv", "results/spin_off_no_list_first_closes.json")),
    ("failures_ruled, failures_ruled_afternoon_of_8_dec",
     "EXE is gone at its last traded bar before the gap; CIVI's day of 1 May 2017 ends its stretch as gone",
     "research.lab.series (the gap rule) and the table of fixes ('gone')", ("split_list_fixes.csv",)),
    ("identity_rule, identity_cuts",
     "which bars are a key's own: a series ends at its last bar with volume (padded bars never count as trading); the cuts by a filing's day "
     "or by SEC's dated lists (CR, SW, WRK, CCE, AZPN and six more)",
     "research.lab.series.pieces_for and own_stretches, by research.lab.prices.stretches_for", ("series_rulings.csv", "price_pieces.csv")),
    ("split_lists_corrected (g), (m)", "a hold that contains a pass gets no return: AA October and November 2016, ARNC April 2020, PRG November 2020",
     "price_pieces.csv ('passed to a company handed out') and no_return_months.csv, by research.lab.returns.for_members",
     ("no_return_months.csv", "price_pieces.csv")),
    ("split_lists_corrected (n)", "momentum is never read across a cut: the engine is handed only a name's bars since its last cut",
     "research.lab.loader.segment_closes", ()),
    ("dividends_listed_twice_taken_out_once_8_dec_night",
     "a dividend Alpaca's list holds twice is taken out of the fully adjusted closes once: 43 symbol-days of 16 names",
     "research.lab.prices.dividend_changes, applied by stretches_for to the fully adjusted closes only; the list of dividend events counts "
     "such a day once", ("dividends_listed_twice.csv",)),
    ("sector_source_confirmed",
     "the Phase 0 baseline's sectors exactly: the Finnhub industry where one is held and the name agrees, else Phase 0's fallback by SEC "
     "industry code; the biotech quirk included; the engine's classification pinned",
     "profile_of in this script (the rule of wrapped_match_phase0.py); research.lab.engine_pin", ()),
    ("membership_prepared", "membership back to January 2016: 28 aliases and 6 rows the logs lack; exactly 500 and 400 companies on all 68 months",
     "the lab's monthly membership tables (panels/phase1/membership_monthly_<index>.parquet)", ()),
    ("grid_and_returns (the WS00-U4 rule), secondary_tests (g) (the bankruptcy-gap rule); both rules are registered in ws-00.yaml outside "
     "this entry: WS00-U4 and phase_1_decisions, bankruptcy_gaps",
     "a name is gone at its last bar before a gap of more than 30 days; its return runs to its last traded close",
     "research.lab.series and research.lab.returns.forward_return", ()),
    ("long_holds_and_the_bar_amended_8_dec, the_bar_confirmed_and_the_report_amended_8_dec",
     "every bar is the exact Student's t, with the engine's figure beside it; 63 and 126 trading days on the fixed offset; 252 as figures only",
     "research.lab.stats.students_t_bar and non_overlapping, by research.lab.h2016", ()),
    ("the_placebo_bar_added_8_dec, rulings_on_the_open_points_8_dec_night (a), rulings_before_stage_1_10_dec (g), (h) and (j)",
     "both bars for the primary test: 4,000 sticky noise features an index from the seed 20162021, drawn inside this run; the primary test is "
     "the only verdict, in the three sentences fixed before the run; every secondary figure shows one t with its Student's bar",
     "research.lab.placebo.sticky_ts, research.lab.h2016.primary, reading and figures", ()),
    ("rulings_on_the_three_points_10_dec_evening (a), (b), (d), (e) and (i)",
     "how the run judges and what it shows, ruled before stage 1: 'momentum missing' is fewer than 253 bars handed to the engine; a month that "
     "fails a gate before the window's first month is listed and does not count; an index that is 'not reliable' shows no number; two "
     "figures added with no verdict, (h) the months entered from February 2017 and (i) price-only returns beside the composite",
     "research.lab.h2016.bars_handed, comparability, gates, why_not_reliable and kept_as_not_reliable; secondary tests (h) and (i) in "
     "stage_run", ()),
)
NOT_APPLIED = ()                                 # nothing since 10 Dec 2026: Varex's and DT Midstream's days take the engine's factor (above)
SAID_WITH_THE_RESULT = (
    "A pass is supporting evidence, not a clean holdout (what_a_result_may_be_called, seen_status).",
    "Sectors are today's labels applied to the past; names that left before 2021 are on the fallback (limits 4; sector_source_confirmed).",
    "Dividends missing from Alpaca's list understate a payer's return, which leans against the valuation factor (limit 7): about 2.4% of "
    "filed dividends flagged, not a miss rate.",
    "Before 2021 which company a ticker meant rests on the change log alone (limit 6); Talen's check is thin (identity_cuts, a).",
    "67 member months have no twelve-month momentum because of the lab's cuts: 32 by the three passes with no same-company join (a join "
    "would give back 30) and 35 by a cut the engine may not read across (split_lists_corrected, l and n).",
    "4 member months have no 21-day return because of a pass: AA October and November 2016, ARNC April 2020, PRG November 2020 "
    "(split_lists_corrected, c, g and m).",
    "Known limits, not fixed: Silgan's dividend of 30 May 2017; First Financial's kind (3 member months of Aimco, 3%); Coty's count from "
    "before its deal (13 member months); OZK, CADE, SBNY and FRC have no facts file (235 member months); six successions not carried on "
    "(24 member months at most within a year of the change); Broadcom (12 at most); 35 names not searched for an earlier number (44 member "
    "months, in 23 names) (split_lists_corrected, o).",
    "Where a split's factor is close to 1 (SL Green, 0.97) whether a share count already stands on it is decided by a difference of a few "
    "percent and can go either way: the size of that is the 3% (split_scaling_fixed).",
    "Hilton (January 2017) and DuPont (June 2019) keep the engine's spin-off factor, 0.693 and 0.754, where Alpaca's own adjustment reads "
    "0.684 and 0.706 (split_lists_corrected, f and o).",
    "Before the fix of the dividends listed twice those holds overstated a payer's return, the opposite of limit (7), which stands "
    "(dividends_listed_twice_taken_out_once_8_dec_night).",
    "That the failure check moves little is not 'failures do not matter': the logs' wording and the dates of leaving an index are why. Most "
    "names that failed had left their index, for size, before their shares stopped trading (what_the_failure_check_reaches_at_each_hold).",
    "At 63 and 126 trading days the fixed offset's dates are not quite apart: 12 of the 26 neighbouring pairs at 63 trading days share 1 to "
    "3 trading days, 11 of 19 at 126 (registry phase-1.yaml, the remedy; long_holds_and_the_bar_amended_8_dec).",
    "The data check (returns from events) compares Alpaca with itself on the spin-offs left as they are (HSIC, TT, TechnipFMC), and the "
    "lab's list of events lacks three special dividends the series carries (Equity Residential 1 March 2016; Symantec 4 March 2016 and "
    "NortonLifeLock 3 February 2020, the key GEN), so those holds show as differences (split_lists_corrected, r; "
    "open_points_before_the_go_8_dec, 4).",
    "Spin-offs that keep Alpaca's own adjustment: HSIC (an expected rate), TT (no rate) and TechnipFMC (Technip Energies, listed in Paris: no "
    "first close can be pulled; one S&P 500 member hold at 21 trading days, entered 1 February 2021, and 3, 6 and 12 at the longer holds, "
    "read Alpaca's own factor 0.7003; how far that is from the engine's factor is NOT KNOWN, so its effect on those holds CANNOT BE SHOWN TO "
    "BE UNDER 1%; accepted by the owner as a known limit; no member month's momentum looks back over the day); Altaba's step of 24 September "
    "2019 is not explained (rulings_on_the_open_points_8_dec_night, c; varex_and_dt_midstream_take_the_engines_factor_10_dec; "
    "rulings_on_the_three_points_10_dec_evening, h).",
    "'Momentum missing' in the comparability check is no twelve-month momentum: fewer than 253 bars handed to the engine. The months entered "
    "to January 2017 have it for no name, whatever the engine scored on its six-month fallback. The count by 'no momentum score at all' is "
    "shown beside it and judges nothing (rulings_on_the_three_points_10_dec_evening, a).",
    "A month that fails a gate before the window's first month is listed and is not in the window; every month from the first onward "
    "counts (rulings_on_the_three_points_10_dec_evening, d).",
    "An index that is 'not reliable' shows no number: its figures are in the result file under that label "
    "(rulings_on_the_three_points_10_dec_evening, e).",
    "Two figures were added on 10 Dec 2026, before the run, each with no verdict: (h) the composite on the months entered from February "
    "2017, and (i) the composite against price-only returns beside the primary's figure. Neither can turn the primary test "
    "(rulings_on_the_three_points_10_dec_evening, b and i).",
    "How Alpaca makes the factor its series carries on a spin-off's day varies from event to event (rulings_before_stage_1_10_dec, f); "
    "wherever terms and a close are cited and checked the engine's factor is used.",
    "Dividends listed twice and not fixed: GE on 25 June 2021 (0.08%) and Aaron's on 16 September 2020 "
    "(dividends_listed_twice_taken_out_once_8_dec_night).",
    "The platform version (d) is the lab's reading of it: today's list on the lab's own bars with the lab's cuts and corrections, on the "
    "months that pass the gates; the monthly job fetches its own bars. It is not what the monthly job would have printed to the row "
    "(the_leads_readings_and_the_comparison_10_dec).",
    "Six second share classes are not companies and have no row; ACE and TW are members only in January 2016, which has no price "
    "(open_points_before_the_go_8_dec, 7).",
)


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def plain(value):
    """A result with every key and date as text, so that it can be written as JSON."""
    if isinstance(value, dict):
        return {str(key): plain(found) for key, found in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [plain(found) for found in (sorted(value, key=str) if isinstance(value, (set, frozenset)) else value)]
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, (date, Path)):
        return str(value)
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        return value.item()
    return value


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def tables_stamp() -> dict:
    """Every table this run reads, with its rows (or bytes) and a hash, so that the result says exactly what it was made from."""
    named = sorted({name for _, _, _, tables in CORRECTIONS for name in tables})
    found = {name: HERE / name for name in named}
    # the aliases and the rows the logs lack: read in stage 2 for the failure check (failures_exe_civi.log_rows)
    found.update({("ws-00/" if path.parent.name == "ws-00" else "") + path.name: path for path in list(logs.ALIAS_FILES) + list(logs.EXTRA_FILES)})
    found.update({"ws-00/past_members.csv": HERE.parent / "ws-00" / "past_members.csv", "new_members.csv": HERE / "new_members.csv",
                  "lab/engine_sector_snapshot.json": Path(engine_pin.SNAPSHOT),
                  **{f"panels/phase1/membership_monthly_{index}.parquet": paths.panels("phase1", f"membership_monthly_{index}.parquet") for index in INDEXES}})
    out = {}
    for name, path in sorted(found.items()):
        body = paths.must_exist(path).read_bytes()
        out[name] = {"sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
                     "rows": body.count(b"\n") - 1 if name.endswith(".csv") else None}
    return out


class World:
    """Both indexes as the lab has them: the calendar, the months, the members, the door's loaders and the lab's source for scoring."""

    def __init__(self):
        self.files = prices.default_files()
        spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
        all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
        self.days = calendar.covered(all_days, last_price_day=prices.last_price_day(self.files))
        self.months, self.members = {}, {}
        for index in INDEXES:
            table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
            self.months[index] = [calendar.Month(label, the_day(as_of), the_day(entry))
                                  for label, as_of, entry in sorted({(row.month, row.as_of, row.entry) for row in table.itertuples()})]
            self.members[index] = {label: sorted(rows["key"]) for label, rows in table.groupby("month", sort=True)}
        self.no_return = frozenset(prices.default_no_return_months())
        self.todays = {index: sorted(universe.tickers(index)) for index in INDEXES}
        self._stretches: dict[tuple, list] = {}
        self.not_loaded: dict[str, str] = {}
        self._source = None
        self.profile_source: dict[str, str] = {}
        # Every name's ticker, from the two tables of members alone. A WORLD HAS IT FROM THE MOMENT IT IS MADE. Until 10 Dec 2026 it
        # was set inside source(), which only stage 1 calls: stage 2, in a process of its own, stopped at its data check for want
        # of it. Nothing a stage asks a World for is set anywhere but here (tests/research/test_lab_h2016_run_script.py).
        self._past = {row["key"]: row for row in rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
        self._new = {row["key"]: row for row in rows_of(HERE / "new_members.csv")}
        self.ticker_of = h2016.ticker_of(self._past, self._new)

    def load_total(self, key: str) -> list:
        return self._load(key, "all")

    def load_price_only(self, key: str) -> list:
        return self._load(key, "split")

    def _load(self, key: str, kind: str) -> list:
        """A name's stretches for the returns door. A name the lab cannot load has no price series: its return is missing and
        counted, and the name is kept with the reason."""
        if (key, kind) not in self._stretches:
            try:
                self._stretches[(key, kind)] = prices.stretches_for(key, self.files, adjusted=kind)
            except (ValueError, FileNotFoundError) as exc:
                self.not_loaded[f"{key} ({prices.ADJUSTED[kind]})"] = f"{type(exc).__name__}: {str(exc)[:140]}"
                self._stretches[(key, kind)] = []
        return self._stretches[(key, kind)]

    def source(self) -> loader.Lab:
        """The lab's own source, with the sector profile the registration names (sector_source_confirmed): the Finnhub industry
        where one is held and the company name agrees, else Phase 0's fallback by SEC industry code (the rule of
        wrapped_match_phase0.py, and for a name that left an index in 2016-2020 the fallback, since no Finnhub profile is saved
        for it and none is asked for)."""
        if self._source is not None:
            return self._source
        listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
        live = dict(edgar_raw.ticker_map(listing))
        today = dict(live)
        past, new = self._past, self._new
        for row in list(rows_of(HERE.parent / "ws-00" / "past_members.csv")) + list(new.values()):
            if row["cik"]:
                today[row["key"]] = row["cik"]
        earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
        carried = numbers.read_carried_on(HERE / "carried_on.csv")
        profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT)), "api_cache.profile")

        def facts_of(cik: str) -> dict | None:
            for folder in ("edgar", "edgar_phase1"):
                path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
                if path.is_file():
                    return edgar_raw.read_json(path)
            return None

        indexes: dict[str, dict] = {}

        def filing_index(cik: str) -> dict:
            if cik not in indexes:
                indexes[cik] = {}
                for folder in ("edgar", "edgar_phase1"):
                    path = paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
                    if path.is_file():
                        indexes[cik] = edgar_raw.read_json(path)
                        break
            return indexes[cik]

        todays = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
        todays_profiles = phase0_sectors.profile_inputs(todays, profile_rows)
        known = [(str(filing_index(live[t]).get("sic") or ""), todays_profiles[t][0]) for t in todays if t in live and t in todays_profiles]
        known = [(sic, bucket) for sic, bucket in known if sic]
        profiles: dict[str, tuple | None] = {}
        fallback, finnhub_held, platform = "Phase 0's fallback by SEC industry code", "the Finnhub industry held for a past member", "the platform's profile"

        def by_code(key: str, cik: str, names: list) -> tuple:
            entry = filing_index(cik)
            bucket, _ = phase0_sectors.bucket_for_sic(entry.get("sic"), known)
            self.profile_source[key] = fallback
            return (bucket or screener.DEFAULT_SECTOR_BUCKET, entry.get("sicDescription") or None, entry.get("name") or next((n for n in names if n), None))

        def profile_of(key: str, _cik) -> tuple | None:
            if key not in profiles:
                if key in past:
                    row = past[key]
                    held_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
                    held = json.loads(held_path.read_text(encoding="utf-8")) if held_path.is_file() else {}
                    sec_names = [filing_index(row["cik"]).get("name") or "", row["sec_title"], row["log_name"]]
                    if held.get("sector") and phase0_identity.names_agree(held.get("name") or "", sec_names):
                        profiles[key] = (screener.classify_sector_bucket(held["sector"]), held["sector"], held["name"])
                        self.profile_source[key] = finnhub_held
                    else:
                        profiles[key] = by_code(key, row["cik"], [row["sec_title"], row["log_name"]])
                else:
                    found = todays_profiles.get(key) or phase0_sectors.profile_inputs([key], profile_rows).get(key)
                    if found is not None:
                        profiles[key] = found
                        self.profile_source[key] = platform
                    elif key in new and new[key]["cik"]:
                        profiles[key] = by_code(key, new[key]["cik"], [new[key]["sec_name"], new[key]["log_name"]])
                    else:
                        profiles[key] = None
                        self.profile_source[key] = "none: the name is not scored"
            return profiles[key]

        self._source = loader.Lab(self.files, today=today, earlier=earlier, carried=carried, facts_of=facts_of, profile_of=profile_of,
                                  ticker_of=self.ticker_of)
        return self._source


def rulings_find_their_series(world: World) -> int:
    """THE RUN STOPS IF A RULING DOES NOT FIND THE SERIES IT WAS MADE ON (dividends_listed_twice_taken_out_once_8_dec_night and
    varex_and_dt_midstream_take_the_engines_factor_10_dec: "or the run stops"). Every name that has a row in the table of
    fixes, the table of dividends listed twice or the table of spin-offs in no list is loaded through the price door in both
    kinds of closes BEFORE anything else, and an error is not caught here: World._load keeps a name it cannot load with the
    reason, which would let such an error pass as a name with no price. The number of names loaded. Levels only; no return."""
    keys = (set(split_lists.read_fixes(world.files.fixes)) | set(double_dividends.read_table(world.files.dividends_twice))
            | set(prices.read_no_list(world.files.no_list)))
    for key in sorted(keys):
        for kind in prices.ADJUSTED:
            prices.stretches_for(key, world.files, adjusted=kind)
    return len(keys)


def file_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def the_months(world: World, index: str, *, smoke: bool) -> tuple[dict, date]:
    """({hold: the months that count at it}, the day the stored window starts). From the calendar alone."""
    stored_start = SMOKE_STORED_START if smoke else h2016.STORED_WINDOW_STARTS[index]
    lo, hi = SMOKE_MONTHS if smoke else (FIRST_MONTH, "9999-12")
    wanted = [month for month in world.months[index] if lo <= month.label <= hi]
    return {hold: h2016.months_that_count(wanted, world.days, hold, stored_start) for hold in h2016.HOLDS}, stored_start


# --- stage 1: the scores, the gates, the comparability check. NO RETURN IS READ. ---------------------------------------

def stage_gates(world: World, index: str, *, purpose: str, smoke: bool, started: float) -> tuple[dict, pd.DataFrame]:
    by_hold, stored_start = the_months(world, index, smoke=smoke)
    months = by_hold[h2016.STEP]
    for month in months:                                  # the lock first: nothing is scored for a month it refuses
        locks.check_entry(month.entry, universe=index, purpose=purpose)
    source, todays = world.source(), set(world.todays[index])
    members = {month.label: world.members[index][month.label] for month in months}
    frames, priced, not_scored = [], {}, Counter()
    for n, month in enumerate(months):
        companies = h2016.companies_of(members[month.label])
        keys = sorted(set(companies) | todays)
        handed = {key: source.name(key, month.as_of, month.entry) for key in keys}
        if smoke and n == 0:
            # January 2016 is scored on 31 December 2015, the day before the first bar: no name has a price. The smoke walks
            # that path here, on a month that is not locked, with every name's bars taken away. Nothing of it is kept.
            import dataclasses

            bare = {key: dataclasses.replace(got, prices=got.prices.iloc[0:0], raw_close=None) for key, got in handed.items()}
            existing.score_names(bare, month.as_of, market_cap=MARKET_CAP)
        left_out: list = []
        table = existing.score_names(handed, month.as_of, market_cap=MARKET_CAP, left_out=left_out)
        table = table.assign(month=month.label, entry=month.entry, universe=index)
        if left_out:
            table = pd.concat([table, pd.DataFrame({"date": month.as_of, "key": left_out, "ticker": [world.ticker_of(key) for key in left_out],
                                                    "status": "no sector profile", "month": month.label, "entry": month.entry,
                                                    "universe": index})], ignore_index=True)
        table["member"], table["today"] = table["key"].isin(set(companies)), table["key"].isin(todays)
        # the bars the engine's momentum reads for the name that day: "momentum missing" is fewer than 253 of them (the owner, 10 Dec 2026)
        table["bars_handed"] = [h2016.bars_handed(handed[key].prices, month.as_of) for key in table["key"]]
        table["entry_price"] = [h2016.has_entry_price(world.load_total(key), month.entry) if key in set(companies) else None for key in table["key"]]
        for key in companies:
            priced[(month.label, key)] = h2016.has_entry_price(world.load_total(key), month.entry)
        not_scored.update(table["status"][table["member"] & (table["status"] != h2016.SCORED)])
        frames.append(table)
        if not smoke and (n % 6 == 0 or n == len(months) - 1):
            say(f"   {index} {month.label}: scored ({n + 1} of {len(months)} months) | {round((time.time() - started) / 60, 1)} min")
    scores = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    scores["profile_source"] = scores["key"].map(world.profile_source)
    member_rows = scores[scores["member"]]
    gate_1, gate_2 = h2016.membership_gate(index, members), h2016.coverage_gate(members, member_rows, priced)
    passed = h2016.gates(gate_1, gate_2)
    on_passing = member_rows[member_rows["month"].isin(passed["passing"])]
    with_a_score = on_passing[h2016.has_a_score(on_passing)]
    sources = Counter(with_a_score["profile_source"].fillna("none"))
    result = {
        "months_that_count_by_hold": {hold: {"months": len(found), "first": found[0].label if found else None, "last": found[-1].label if found else None}
                                      for hold, found in by_hold.items()},
        "the_stored_window_starts": stored_start, "gate_1_membership": gate_1, "gate_2_coverage": gate_2, "gates": passed,
        # with no month passing there is no window and the test is "not run", in stage 2's own words; else "not reliable" where it is so
        "result_if_not_reliable": (None if passed["reliable"] else h2016.NOT_RELIABLE if passed["passing"] else "not run: no month passes the gates"),
        "why_not_reliable": h2016.why_not_reliable(passed),
        "comparability_check": h2016.comparability(on_passing), "coverage": h2016.coverage_tables(member_rows),
        "member_rows_not_scored_by_status": dict(not_scored),
        "sector_source_of_the_scored_member_rows": {"rows": int(len(with_a_score)), "by_source": dict(sources),
                                                    "share_on_the_fallback": (sources.get("Phase 0's fallback by SEC industry code", 0) / len(with_a_score))
                                                    if len(with_a_score) else None},
        "names_of_todays_list_scored_beside": int(scores[scores["today"]]["key"].nunique()),
    }
    return result, scores


# --- stage 2: the returns and every figure ------------------------------------------------------------------------------

def returns_of(world: World, index: str, months: list, keys_of: dict, hold: int, *, purpose: str, load_name) -> pd.DataFrame:
    """One row a name a month through the returns door: month, date (the entry day), key, ret, gone, last_trade, why."""
    rows = [{"month": month.label, "entry": month.entry, "universe": index, "key": key} for month in months for key in keys_of[month.label]]
    frame = pd.DataFrame(rows, columns=["month", "entry", "universe", "key"])
    if not len(frame):
        return pd.DataFrame(columns=["month", "date", "key", "ret", "gone", "last_trade", "why"])
    got = returns.for_members(frame, load_name, world.days, hold, purpose=purpose, no_return=world.no_return)
    return pd.DataFrame({"month": frame["month"], "date": frame["entry"], "key": frame["key"],
                         "ret": pd.to_numeric(pd.Series(list(got["return_pct"]), index=frame.index), errors="coerce"),
                         "gone": list(got["gone"]), "last_trade": list(got["last_trade"]), "why": list(got["why"])})


def ics_of(frame: pd.DataFrame, column: str) -> dict:
    """{entry day: rank IC} of one column of scores against the returns, over the rows handed in."""
    return stats.ic_by_date(frame.assign(value=pd.to_numeric(frame[column], errors="coerce"))[["date", "value", "ret"]])


def the_failures(world: World, index: str, table: pd.DataFrame, hold: int, readings: dict) -> pd.DataFrame:
    """The rows of one hold's returns that secondary test (g) reaches: the name gone inside the hold, with a return, and its
    going a failure by the registered words. With the reading of each."""
    gone = table[table["gone"].fillna(False).astype(bool) & table["ret"].notna()]
    found = []
    for row in gone.itertuples():
        followed = reach.follow(world.load_total(row.key), row.date, hold, world.days)
        how = h2016.failure_reading(row.key, ends=followed["ends"], why=followed["why"], **readings)
        if how is not None:
            found.append({"month": row.month, "key": row.key, "ret": float(row.ret), "last_trade": row.last_trade, "reading": how})
    return pd.DataFrame(found, columns=["month", "key", "ret", "last_trade", "reading"])


def data_check(world: World, index: str, table: pd.DataFrame, dividends: dict, fixes: dict, engine_factors: dict, no_list: dict) -> dict:
    """THE DATA CHECK (returns_series_confirmed): the total return built from the closes as traded and the events, beside the
    door's adjusted-series return, for every member hold of the main test, by event_returns_check.py's rule. Not a second test."""
    loaded: dict[str, dict | None] = {}

    def name(key: str):
        if key not in loaded:
            stretches = world.load_total(key)
            if not stretches:
                loaded[key] = None
            else:
                spin = event_returns.spin_off_factors(fixes.get(key, []), engine=engine_factors.get(key, {}), no_list=no_list.get(key, []))
                loaded[key] = {"stretches": stretches, "raw": pd.Series({day: close for day, close, _ in prices.own_bars(key, world.files)}),
                               "splits": prices.share_splits(key, world.files), "spin_offs": spin["factors"],
                               "alpacas_own": spin["from_alpacas_own_series"], "dividends": dividends.get(world.ticker_of(key), [])}
        return loaded[key]

    counts, not_compared, differing, alpaca_with_itself = Counter(), Counter(), {}, []
    for row in table[table["ret"].notna()].itertuples():
        got = name(row.key)
        if got is None:
            not_compared["no price series"] += 1
            continue
        exit_day = world.days[bisect_left(world.days, row.date) + h2016.STEP]
        stretch = next((s for s in got["stretches"] if row.date in s["closes"].index), None)
        if stretch is None or exit_day not in stretch["closes"].index:
            not_compared["no own bar on the entry day or the exit day in one stretch"] += 1
            continue
        try:
            built = event_returns.total_return(got["raw"], row.date, exit_day, dividends=got["dividends"], splits=got["splits"], spin_offs=got["spin_offs"])
        except ValueError as exc:
            not_compared["an event on a day with no bar: " + str(exc)[:50]] += 1
            continue
        if built is None:
            not_compared["no return from events"] += 1
            continue
        in_hold = [what for what, events in (("dividend", got["dividends"]), ("split", got["splits"]), ("spin-off", got["spin_offs"]))
                   if any(row.date < day <= exit_day for day, _ in events)]
        kind = "an event in the hold" if in_hold else "no event in the hold"
        if any(row.date < day <= exit_day for day in got["alpacas_own"]):      # split_lists_corrected (r): "it compares Alpaca with itself"
            alpaca_with_itself.append(f"{row.key} {row.month}")
        a, b = float(stretch["closes"][row.date]), float(stretch["closes"][exit_day])
        allowed = (0.005 / a + 0.005 / b) * (1 + abs(row.ret) / 100.0) * 100.0 + ON_TOP
        gap = abs(built - row.ret)
        if gap <= allowed:
            counts[f"the same to rounding, {kind}"] += 1
        else:
            counts[f"a difference, {kind}"] += 1
            item = differing.setdefault(row.key, {"rows": 0, "largest": 0.0, "first_month": row.month, "kinds": Counter()})
            item["rows"] += 1
            item["largest"] = round(max(item["largest"], gap), 4)
            item["kinds"][", ".join(in_hold) or "no event"] += 1
    for item in differing.values():
        item["kinds"] = dict(item["kinds"])
    return {"what_this_is": "a data check that the two ways of building a total return agree; not a second test and not a second result",
            "the_rule": "event_returns_check.py's: the same when the two differ by no more than what rounding two closes to half a cent allows "
                        f"plus {ON_TOP} of a point; a hold whose entry day and exit day are not in one stretch is not compared",
            "compared": int(sum(counts.values())), "counts": dict(counts), "not_compared": dict(not_compared), "names_that_differ": len(differing),
            "holds_that_compare_alpaca_with_itself": {"what": "the hold contains a spin-off's day left as it is, where the event's factor is the "
                                                               "one Alpaca's own series carries (split_lists_corrected, r)",
                                                      "rows": len(alpaca_with_itself), "which": alpaca_with_itself},
            "differences_by_name": dict(sorted(differing.items(), key=lambda pair: -pair[1]["largest"]))}


def stage_run(world: World, index: str, gate: dict, scores: pd.DataFrame, *, purpose: str, smoke: bool, seed: list, blocks: int, block: int,
              started: float) -> dict:
    by_hold, _ = the_months(world, index, smoke=smoke)
    passing = list(gate["gates"]["passing"])
    first_month = gate["gates"]["first_month"]
    comparable, reliable = bool(gate["comparability_check"]["passes"]), bool(gate["gates"]["reliable"])
    if not passing:
        return {"primary_test": None, "reading": "not run: no month passes the gates"}       # "reported as not run, with the reason"
    months = {hold: [month for month in found if month.label in passing] for hold, found in by_hold.items()}
    companies = {label: h2016.companies_of(world.members[index][label]) for label in passing}
    member_scores = scores[scores["member"] & scores["month"].isin(passing)]
    scored = member_scores[h2016.has_a_score(member_scores)].copy()
    scored["date"] = scored["entry"].map(the_day)
    columns = ["month", "key", "sector_bucket", "score", "score_corrected", *h2016.FACTOR_COLUMNS.values()]

    def joined(table: pd.DataFrame) -> pd.DataFrame:
        return scored[columns].merge(table[["month", "date", "key", "ret"]], on=["month", "key"], how="inner")

    def noise_of(frame: pd.DataFrame, hold: int) -> list:
        return placebo.sticky_ts(seed, passing, companies, frame[["month", "date", "key", "ret"]], first_month=first_month, step=h2016.STEP,
                                 horizon=hold, blocks=blocks, block=block)

    # the returns, total, of every member company at each hold
    totals = {hold: returns_of(world, index, months[hold], companies, hold, purpose=purpose, load_name=world.load_total) for hold in h2016.HOLDS}
    frames = {hold: joined(totals[hold]) for hold in h2016.HOLDS}
    say(f"   {index}: the returns are read ({', '.join(str(len(frames[hold])) for hold in h2016.HOLDS)} scored rows at 21, 63, 126 and 252 trading "
        f"days) | {round((time.time() - started) / 60, 1)} min")

    # THE PRIMARY TEST, the only verdict
    main = frames[h2016.STEP]
    noise = {h2016.STEP: noise_of(main, h2016.STEP)}
    primary = h2016.primary(ics_of(main, "score_corrected"), noise[h2016.STEP])
    verdict = h2016.reading(primary["mean_ic"], clears_both=primary["clears_both"], comparable=comparable, reliable=reliable)
    say(f"   {index}: the primary test is made | {round((time.time() - started) / 60, 1)} min")

    secondary: dict = {}
    # (a) and (b): each factor alone
    secondary["a_each_factor_alone"] = {factor: h2016.figures(ics_of(main, column), hold=h2016.STEP, first_month=first_month, shared_between=4)
                                        for factor, column in h2016.FACTOR_COLUMNS.items()}
    secondary["b_valuation_alone"] = h2016.figures(ics_of(main, h2016.FACTOR_COLUMNS["valuation"]), hold=h2016.STEP, first_month=first_month)
    # (c) the composite sector-neutral
    neutral, left_out = stats.neutral(main.assign(value=main["score_corrected"], sector=main["sector_bucket"]), by="sector")
    secondary["c_sector_neutral"] = {**h2016.figures(stats.ic_by_date(neutral), hold=h2016.STEP, first_month=first_month), "names_left_out": left_out}
    # (d) the platform version: today's list, the engine's market cap, price-only returns
    todays = scores[scores["today"] & scores["month"].isin(passing) & (scores["status"] == h2016.SCORED) & scores["score"].notna()].copy()
    todays["date"] = todays["entry"].map(the_day)
    listed = {label: sorted(set(scores[scores["today"] & (scores["month"] == label)]["key"])) for label in passing}
    price_only = returns_of(world, index, months[h2016.STEP], listed, h2016.STEP, purpose=purpose, load_name=world.load_price_only)
    platform = todays[["month", "key", "score"]].merge(price_only[["month", "date", "key", "ret"]], on=["month", "key"], how="inner")
    secondary["d_platform_version"] = {**h2016.figures(ics_of(platform, "score"), hold=h2016.STEP, first_month=first_month),
                                       "rows": int(len(platform)), "rows_with_a_return": int(platform["ret"].notna().sum())}
    # (e) the longer holds
    secondary["e_longer_holds"] = {}
    for hold in h2016.HOLDS[1:]:
        if placebo.gets_a_verdict(h2016.STEP, hold):
            noise[hold] = noise_of(frames[hold], hold)
        secondary["e_longer_holds"][hold] = {**h2016.figures(ics_of(frames[hold], "score_corrected"), hold=hold, first_month=first_month,
                                                             noise_ts=noise.get(hold)),
                                             "months": len(months[hold]), "rows": int(len(frames[hold]))}
        say(f"   {index}: (e) at {hold} trading days is made | {round((time.time() - started) / 60, 1)} min")
    # (f) the names with all four factors
    all_four = main[main[list(h2016.FACTOR_COLUMNS.values())].notna().all(axis=1)]
    secondary["f_all_four_factors"] = {**h2016.figures(ics_of(all_four, "score_corrected"), hold=h2016.STEP, first_month=first_month),
                                       "rows": int(len(all_four)), "of": int(len(main))}
    # (g) the failure sensitivity runs, at every hold
    keys = sorted({key for found in companies.values() for key in found})
    removals: dict[str, list] = {}
    for row in logs.log_rows(frozenset(keys)):
        if row["side"] == "removed":
            removals.setdefault(row["key"], []).append(row)
    fixes = split_lists.read_fixes(world.files.fixes)
    readings = {"failed_by_log": {key for key, found in removals.items() if any(r["exit_kind"] == phase0_membership.FAILED for r in found)},
                "shut_out": {key for key, found in removals.items() if any(r["exit_kind"] == phase0_membership.TAKEN_OVER or r["says_renamed"] for r in found)},
                "ruled_gone": {key for key, found in fixes.items() if any(row["price_series"] == "gone" for row in found)}}
    secondary["g_failure_sensitivity"] = {}
    for hold in h2016.HOLDS:
        reached = the_failures(world, index, totals[hold], hold, readings)
        beside = (primary if hold == h2016.STEP else secondary["e_longer_holds"][hold])
        at_hold = {"reached": reached.to_dict("records"), "rows_reached": int(len(reached)),
                   "rows_reached_that_have_a_composite_score": int(len(reached.merge(scored[["month", "key"]], on=["month", "key"])))}
        for name, figure in h2016.FAILURE_FIGURES.items():
            if not len(reached):
                at_hold[name] = {"the_same_as_the_result_it_stands_beside": True, "why": "the check reaches no member row at this hold"}
                continue
            hit = set(zip(reached["month"], reached["key"]))
            changed = totals[hold].copy()
            changed["ret"] = [h2016.with_failure_figure(ret, figure) if (month, key) in hit else ret
                              for month, key, ret in zip(changed["month"], changed["key"], changed["ret"])]
            frame = joined(changed)
            its_noise = noise_of(frame, hold) if placebo.gets_a_verdict(h2016.STEP, hold) else None
            made = h2016.figures(ics_of(frame, "score_corrected"), hold=hold, first_month=first_month, noise_ts=its_noise)
            at_hold[name] = {"the_same_as_the_result_it_stands_beside": False,
                             "rows_whose_return_is_changed": int(sum((month, key) in hit for month, key in zip(frame["month"], frame["key"]))), **made}
        at_hold["the_result_it_stands_beside_mean_ic"] = beside.get("mean_ic") if isinstance(beside, dict) else None
        secondary["g_failure_sensitivity"][hold] = at_hold
    # (h) the composite as in the primary test, on the months where every name has a full year of bars: entered from
    # February 2017 (the owner, 10 Dec 2026: "one figure only ... with no verdict")
    full_year = main[main["month"] >= h2016.FULL_YEAR_FROM]
    secondary["h_months_entered_from_february_2017"] = {
        **h2016.figures(ics_of(full_year, "score_corrected"), hold=h2016.STEP, first_month=first_month),
        "months_from": h2016.FULL_YEAR_FROM, "rows": int(len(full_year)), "of": int(len(main))}
    # (i) the composite as in the primary test against PRICE-ONLY returns, beside the primary's figure (the owner, 10 Dec 2026:
    # "total return as the main figure, price-only beside it ... a figure, no verdict")
    beside_it = joined(returns_of(world, index, months[h2016.STEP], companies, h2016.STEP, purpose=purpose, load_name=world.load_price_only))
    secondary["i_price_only_beside_the_composite"] = {
        **h2016.figures(ics_of(beside_it, "score_corrected"), hold=h2016.STEP, first_month=first_month),
        "rows": int(len(beside_it)), "rows_with_a_return": int(beside_it["ret"].notna().sum())}
    say(f"   {index}: the secondary tests are made | {round((time.time() - started) / 60, 1)} min")

    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", DIVIDENDS)).read_text(encoding="utf-8"))
    dividends = event_returns.dividends_by_symbol(saved["rows"], counted_once=double_dividends.counted_once(double_dividends.read_table(world.files.dividends_twice)))
    check = data_check(world, index, totals[h2016.STEP], dividends, fixes, prices.spin_off_factors(world.files.spin_off_factors),
                       prices.read_no_list(world.files.no_list))

    door = totals[h2016.STEP]
    made = {
        "months": {hold: {"months": len(found), "first": found[0].label if found else None, "last": found[-1].label if found else None}
                   for hold, found in months.items()},
        "the_windows_first_month": first_month,
        "member_rows_at_21_trading_days": {"companies": int(len(door)), "with_a_return": int(door["ret"].notna().sum()),
                                           "gone_inside_the_hold": int(door["gone"].fillna(False).astype(bool).sum()),
                                           "no_return_by_reason": dict(Counter(door["why"][door["ret"].isna()])),
                                           "scored_with_a_return": int(main["ret"].notna().sum())},
        "primary_test": primary, "label": None if comparable else h2016.NOT_COMPARABLE, "reading": verdict,
        "the_reading_is_the_only_verdict": True, "noise": {"seed": seed, "blocks": blocks, "features_a_block": block, "features": blocks * block},
        "secondary_tests": secondary, "data_check_returns_from_events": check,
    }
    # The owner, 10 Dec 2026: an index that is "not reliable" shows no number; its figures are kept in the result under that label
    return made if reliable else h2016.kept_as_not_reliable(made, gate["gates"])


def num(value, spec: str) -> str:
    """A number as it is printed, or "none": a line that is printed never stops a run whose result is already made."""
    return "none" if value is None or value != value else format(value, spec)


def shown(figure: dict | None) -> str:
    """One secondary figure as it is printed: its mean IC, its months and ONE t with its Student's bar beside it. No verdict."""
    if not figure or figure.get("mean_ic") is None:
        return "not run: no mean IC"
    return (f"mean IC {num(figure['mean_ic'], '+.4f')} on {figure.get('n_dates')} months, t {num(figure.get('t'), '.2f')}, the Student's bar "
            f"{num(figure.get('students_bar_shown'), '.4f')} shown beside it; a figure, no verdict")


def stage_1_lines(index: str, gate: dict) -> list[str]:
    """What stage 1 prints for one index: the window, the months listed before it, the months that fail in it, and the
    comparability check with both counts of momentum missing."""
    found, check = gate["gates"], gate["comparability_check"]
    beside = check["beside_it_no_momentum_score_at_all"]
    return [
        f"{index}: the window's first month is {found['first_month']}; before it, listed and not counted: {found['before_the_window'] or 'none'}",
        f"{index}: {len(found['passing'])} of the window's {found['months_in_the_window']} months pass both gates; failing {found['failing'] or 'none'}; "
        f"which gate: {found['which_gate_failed'] or 'none'}; reliable {found['reliable']}"
        + (f" ({gate['why_not_reliable']})" if gate.get("why_not_reliable") else ""),
        f"{index} comparability: valuation coverage {num(check['valuation_coverage'], '.3f')} (passes {check['valuation_passes']}); months with no "
        f"twelve-month momentum (fewer than {h2016.TWELVE_MONTH_BARS} bars handed to the engine) for more than a fifth of the scored names: "
        f"{len(check['months_with_momentum_missing_for_more_than_a_fifth'])} of {len(check['momentum_missing_by_month'])}, a share of "
        f"{num(check['share_of_months'], '.3f')} against more than {h2016.MONTHS_OVER} (passes {check['momentum_passes']}); beside it, by no momentum "
        f"score at all: {len(beside['months_over_a_fifth'])}; scored rows with {h2016.TWELVE_MONTH_BARS} bars or more and no momentum score: "
        f"{check['scored_rows_with_a_full_year_of_bars_and_no_momentum_score']}; scored rows with fewer and a momentum score (the engine's "
        f"fallback): {check['scored_rows_without_a_full_year_that_have_a_momentum_score']} | the check passes {check['passes']}",
    ]


def stage_2_lines(index: str, made: dict) -> list[str]:
    """What stage 2 prints for one index. An index that is "not reliable" prints the words and why, and no figure (the owner, 10
    Dec 2026); "not comparable to the baseline" still prints its number, under that label."""
    lines, got = [], made.get("primary_test")
    if got:
        lines.append(
            f"{index} PRIMARY TEST: mean IC {num(got.get('mean_ic'), '+.4f')}, t {num(got.get('t'), '.2f')} on {got.get('n_dates')} months | the "
            f"Student's bar {num(got.get('students_bar'), '.4f')} (the engine's {num(got.get('engines_bar'), '.4f')}), the noise bar "
            f"{num(got.get('noise_bar'), '.4f')} | noise beyond the t {num(got.get('share_of_noise_beyond_the_t'), '.2%')}, beyond the Student's bar "
            f"{num(got.get('share_of_noise_beyond_the_students_bar'), '.2%')} | clears both: {got.get('clears_both')}"
            + (f" | LABEL: {made['label']}" if made.get("label") else ""))
        secondary = made.get("secondary_tests") or {}
        lines.append(f"{index} beside it, PRICE-ONLY returns, secondary test (i): {shown(secondary.get('i_price_only_beside_the_composite'))}")
        lines.append(f"{index} the months entered from February 2017, secondary test (h): {shown(secondary.get('h_months_entered_from_february_2017'))}")
    if made.get("why"):
        lines.append(f"{index}: NOT RELIABLE: {made['why']}. No figure of the test is shown for this index; they are kept in the result file under "
                     "that label.")
    lines.append(f"{index} READING: {made.get('reading')}")
    share = (made.get("sector_source_of_the_scored_member_rows") or {}).get("share_on_the_fallback")
    lines.append(f"{index}: scored member rows whose sector is Phase 0's fallback by SEC industry code: "
                 + (num(share, '.1%') if share is not None else "none scored"))
    return lines


def show_plan(world: World) -> None:
    say("WS00-H2016, THE PLAN. Nothing is read but the calendar and the tables' own bytes. NOT A RUN.")
    for index in INDEXES:
        by_hold, stored_start = the_months(world, index, smoke=False)
        say(f"{index}: the stored window starts {stored_start}; months that count, before the gates: " + "; ".join(
            f"{hold} trading days: {len(found)} ({found[0].label} to {found[-1].label})" if found else f"{hold}: none" for hold, found in by_hold.items()))
        say(f"   the noise seed: {h2016.seed_for(index)} + the block, blocks 0 to {BLOCKS - 1} of {BLOCK} sticky features")
    say(f"\nEVERY CORRECTION THIS RUN USES ({len(CORRECTIONS)}):")
    for n, (entry, what, how, tables) in enumerate(CORRECTIONS, 1):
        say(f"{n:2d}. [{entry}] {what}\n      applied by: {how}" + (f"\n      tables: {', '.join(tables)}" if tables else ""))
    say("\nRECORDED AND NOT APPLIED:" + ("" if NOT_APPLIED else " nothing"))
    for entry, what in NOT_APPLIED:
        say(f"  - [{entry}] {what}")
    say("\nSAID WITH THE RESULT:")
    for line in SAID_WITH_THE_RESULT:
        say(f"  - {line}")
    stamp = tables_stamp()
    say(f"\ntables read: {len(stamp)}; " + "; ".join(f"{name} {found['rows']} rows" for name, found in stamp.items() if found["rows"] is not None))
    say(f"the registry says the result is recorded: {locks.h2016_recorded()} | a gates file is there: {OUT_GATES.is_file()} | a result file is there: {OUT.is_file()}")
    say("To run: --go gates, then --go run, each ONLY ON THE OWNER'S GO.")


def scores_path(index: str) -> Path:
    return paths.panels("phase1", f"ws00_h2016_scores_{index}.parquet")


def smoke_folder(given: str) -> Path:
    """The folder the smoke's two commands share. It must be outside the working copy and outside the data folder: the smoke
    writes nothing in either, so it can never be taken for a stage of the test or stand in the way of one."""
    folder = Path(given).resolve()
    for root, what in ((Path(working_copy.REPO).resolve(), "the working copy"), (Path(paths.data_root()).resolve(), "the data folder")):
        if folder == root or root in folder.parents:
            raise ValueError(f"the smoke's folder {folder} is inside {what}; give one outside it")
    return folder


def disk_now() -> dict:
    """What is on disk where one stage could leave something for the next: every file under the data folder with its size and
    modified time (no file is opened), and git's own list of the working copy, ignored files included."""
    found = {}
    for folder, _, names in os.walk(paths.data_root()):
        for name in names:
            path = os.path.join(folder, name)
            try:
                info = os.stat(path)
            except OSError:
                continue
            found[path] = (info.st_size, info.st_mtime_ns)
    git = subprocess.run(["git", "status", "--porcelain", "--ignored"], cwd=working_copy.REPO, capture_output=True, text=True, check=True).stdout
    return {"data": found, "git": sorted(line for line in git.splitlines() if line.strip())}


def left_on_disk(before: dict) -> str:
    """What a command of the smoke left on disk outside its own folder, in one line: the files under the data folder that
    are new, gone or changed in size or modified time since `before`, and the lines of git's list that came or went. This is
    how "stage 2 takes nothing from stage 1 but its files" is measured and not assumed. NOT COVERED: folders outside the
    data folder and the working copy (the user's temporary folder, Python's own caches); a file inside a folder git already
    lists as ignored."""
    now, root = disk_now(), str(paths.data_root())
    data = sorted(os.path.relpath(path, root).replace("\\", "/")
                  + (" (new)" if path not in before["data"] else " (gone)" if path not in now["data"] else " (changed)")
                  for path in set(before["data"]) | set(now["data"]) if before["data"].get(path) != now["data"].get(path))
    git = sorted(set(now["git"]) ^ set(before["git"]))
    return (f"left on disk by this command, outside the smoke's folder: under the data folder ({len(now['data'])} files listed) "
            f"{data or 'nothing new, gone or changed'}; in the working copy, by git's list with ignored files, {git or 'nothing came or went'}")


def smoke_ends(world: World, gates_file: dict, out: dict, started: float) -> int:
    """Where the real stage 2 writes its result and prints it, the smoke's second command checks that the result can be
    written and WRITES NOTHING, makes the lines and SHOWS NONE, and says in counts how far it walked. The form of an index
    that is "not reliable", and the lines it prints, are made here and thrown away."""
    json.dumps(plain(out), default=str)                                          # the result must be writable
    for index in INDEXES:
        gate, made = gates_file["indexes"][index], out["indexes"][index]
        lines_made = len(stage_2_lines(index, made))
        if not made.get("secondary_tests"):              # no month passed the gates, or the index is not reliable: there is nothing more to walk
            say(f"SMOKE {index}, stage 2: ran; reading {made.get('reading')!r}; months {len(gate['gates']['passing'])} of {gate['gates']['months']} "
                f"pass the gates; lines made and not shown: {lines_made}")
            continue
        kept = h2016.kept_as_not_reliable(made, {**gate["gates"], "reliable": False})
        json.dumps(plain(kept), default=str)
        lines_made += len(stage_2_lines(index, kept))
        reached = {hold: found["rows_reached"] for hold, found in made["secondary_tests"]["g_failure_sensitivity"].items()}
        walked = sorted(f"{hold}: {name}" for hold, found in made["secondary_tests"]["g_failure_sensitivity"].items()
                        for name in h2016.FAILURE_FIGURES if not found[name]["the_same_as_the_result_it_stands_beside"])
        say(f"SMOKE {index}, stage 2: ran; months {len(gate['gates']['passing'])} of {gate['gates']['months']} pass the gates; failure rows "
            f"reached by hold {reached}; failure runs walked with changed returns: {walked or 'none'}; data check compared "
            f"{made['data_check_returns_from_events']['compared']} rows; stage 2's lines made and not shown: {lines_made}; the form of a 'not "
            f"reliable' index made and writable")
    guard.assert_scratch(paths.scratch_db())
    say(f"SMOKE, STAGE 2 IS DONE, as a second command: a World made new in this process, and of stage 1 only the gates file and the scores in "
        f"the smoke's folder. Names the lab could not load {len(world.not_loaded)}: {sorted(world.not_loaded)[:12]}. Nothing of the test "
        f"shown, nothing written. | {round((time.time() - started) / 60, 1)} min")
    return 0


def main() -> int:
    started = time.time()
    if ASKED["mode"] == "stop":
        say(f"STOP: {ASKED['why']}. Nothing is run.")
        return 2
    on_disk = disk_now() if SMOKE else None              # the smoke measures what each of its commands leaves on disk
    world = World()
    if ASKED["mode"] == "plan":
        show_plan(world)
        return 0
    run = engine_pin.require_pin()
    try:                                                 # "A ruling must find the step it was made on in the file, or the run stops."
        ruled = rulings_find_their_series(world)
    except (ValueError, FileNotFoundError) as exc:
        say(f"STOP: a ruling does not find the series it was made on: {type(exc).__name__}: {exc}. Nothing is run.")
        return 2
    say(f"every name with a ruling on its price series loads, in both kinds of closes: {ruled} names")
    purpose = "existing_score" if SMOKE else PURPOSE
    seed_of = (lambda index: [SMOKE_SEED, h2016.INDEX_PART[index]]) if SMOKE else h2016.seed_for
    blocks, block = (SMOKE_BLOCKS, SMOKE_BLOCK) if SMOKE else (BLOCKS, BLOCK)

    if SMOKE:
        # THE SMOKE IS ONE STAGE A COMMAND, AS THE REAL RUN IS. Its two commands share a folder outside the working copy and the
        # data folder, and nothing else. It is run before its code is committed: it names no commit and checks no tag.
        try:
            folder = smoke_folder(ASKED["folder"])
        except ValueError as exc:
            say(f"STOP: {exc}. Nothing is run.")
            return 2
        commit, tagged = None, None
        out_gates, scores_at = folder / OUT_GATES.name, (lambda index: folder / scores_path(index).name)
    else:
        if locks.h2016_recorded():
            say("STOP: the registry already holds a result for WS00-H2016. It runs once.")
            return 2
        try:                                             # the owner, 10 Dec 2026: an unclean working copy is refused, and the commit is written
            commit = working_copy.require_clean()
        except working_copy.UncleanWorkingCopy as exc:
            say(f"STOP: {exc}")
            return 2
        tagged = working_copy.tag_commit(TAG)            # "Tag that commit locally ...; the tag is never pushed."
        out_gates, scores_at = OUT_GATES, scores_path
    handed = {"run": run, "commit": commit, "tagged": tagged, "out_gates": out_gates, "scores_at": scores_at, "purpose": purpose,
              "started": started, "on_disk": on_disk}
    if ASKED["stage"] == "gates":
        return do_gates(world, **handed)
    return do_run(world, **handed, seed_of=seed_of, blocks=blocks, block=block)


def do_gates(world: World, *, run: dict, commit: str | None, tagged: str | None, out_gates: Path, scores_at, purpose: str, started: float,
             on_disk: dict | None) -> int:
    """STAGE 1, AS A COMMAND OF ITS OWN: the scores, the gates and the comparability check of both indexes, written to the
    gates file and the scores. The smoke's first command runs these same lines on its own months and into its own folder."""
    if out_gates.exists() or any(scores_at(index).exists() for index in INDEXES):
        say("STOP: stage 1 has been run: its result or its scores are already there. Nothing is run again."
            + (" The smoke's first command wants a folder that holds none of them." if SMOKE else ""))
        return 2
    if not SMOKE and tagged != commit:
        say(f"STOP: the local tag {TAG} is {'not there' if tagged is None else 'on ' + tagged[:7]}; stage 1 runs from the commit it is on, "
            f"and this one is {commit[:7]}. Tag this commit first. Nothing is run.")
        return 2
    out = {"run": run, "commit": commit, "tag": TAG, "stage": "1: the checks that read no return",
           "registration": "research/registry/ws-00.yaml, WS00-H2016",
           "what_this_is": "the scores, the entry prices, the gates and the comparability check; no return is read and no IC is computed",
           "market_cap": MARKET_CAP, "corrections": [{"recorded_under": e, "what": w, "applied_by": h, "tables": list(t)} for e, w, h, t in CORRECTIONS],
           "recorded_and_not_applied": [{"recorded_under": e, "what": w} for e, w in NOT_APPLIED], "tables": tables_stamp(), "indexes": {},
           "scores_files": {}}
    if SMOKE:
        out["this_is_the_smoke_not_the_test"] = f"months entered {SMOKE_MONTHS[0]} to {SMOKE_MONTHS[1]}; nothing here is of WS00-H2016's window"
    made_scores = {}
    for index in INDEXES:                                # BOTH indexes are made before anything is written: a fault in the second leaves no file of the first
        out["indexes"][index], made_scores[index] = stage_gates(world, index, purpose=purpose, smoke=SMOKE, started=started)
    json.dumps(plain(out), default=str)                  # the result must be writable before a scores file is
    for index in INDEXES:
        path = scores_at(index)
        path.parent.mkdir(parents=True, exist_ok=True)
        made_scores[index].to_parquet(path, index=False)
        out["scores_files"][index] = {"file": path.name, "rows": int(len(made_scores[index])), "sha256": file_hash(path)}     # stage 2 holds the file to it
    out["names_the_lab_could_not_load"], out["minutes"] = dict(world.not_loaded), round((time.time() - started) / 60, 1)
    results.write_new(out_gates, plain(out), default=str)                        # the result is written BEFORE a line of it is printed
    guard.assert_scratch(paths.scratch_db())
    lines = [line for index in INDEXES for line in stage_1_lines(index, out["indexes"][index])]
    if SMOKE:                                            # the smoke shows counts and no line of stage 1
        for index in INDEXES:
            found = out["indexes"][index]["gates"]
            say(f"SMOKE {index}, stage 1: months {len(found['passing'])} of {found['months']} pass the gates; scored rows "
                f"{out['scores_files'][index]['rows']}")
        say(f"SMOKE, STAGE 1 IS DONE, as a command of its own. The smoke's folder holds: {sorted(path.name for path in out_gates.parent.iterdir())}. "
            f"Names the lab could not load {len(world.not_loaded)}: {sorted(world.not_loaded)[:12]}. Stage 1's lines made and not shown: "
            f"{len(lines)}. | {out['minutes']} min")
        say("SMOKE: " + left_on_disk(on_disk))
        return 0
    for line in lines:
        say(line)
    say(f"STAGE 1 IS DONE: no return was read. Wrote {out_gates.name} and the scores. STOP for the owner's go on the run. | {out['minutes']} min")
    return 0


def not_in_the_files(gates_file: dict, columns_of: dict) -> list[str]:
    """Every part of TAKEN_FROM_STAGE_1 that the gates file or a scores file does NOT hold; [] where all are there.
    columns_of is {index: the columns of its scores file}."""
    missing = [f"the gates file: {key}" for key in TAKEN_FROM_STAGE_1["the gates file (results/ws00_h2016_gates.json)"] if key not in gates_file]
    if "engine_tree" not in (gates_file.get("run") or {}):
        missing.append("the gates file: run.engine_tree")
    wanted = TAKEN_FROM_STAGE_1["the scores, one file an index (panels/phase1/ws00_h2016_scores_<index>.parquet)"]["columns"]
    for index in INDEXES:
        of_index = (gates_file.get("indexes") or {}).get(index)
        if not isinstance(of_index, dict):
            missing.append(f"the gates file: indexes.{index}")
        else:
            for part, keys in PARTS_OF_AN_INDEX.items():
                if part not in of_index:
                    missing.append(f"the gates file: indexes.{index}.{part}")
                else:
                    missing.extend(f"the gates file: indexes.{index}.{part}.{key}" for key in keys if key not in of_index[part])
        if "sha256" not in ((gates_file.get("scores_files") or {}).get(index) or {}):
            missing.append(f"the gates file: scores_files.{index}.sha256")
        missing.extend(f"the scores of {index}: the column {column}" for column in wanted if column not in columns_of[index])
    return missing


def do_run(world: World, *, run: dict, commit: str | None, tagged: str | None, out_gates: Path, scores_at, purpose: str, started: float,
           on_disk: dict | None, seed_of, blocks: int, block: int) -> int:
    """STAGE 2, AS A COMMAND OF ITS OWN, IN A PROCESS OF ITS OWN: the returns and every figure, on the months and scores stage
    1 fixed. Of stage 1 it has the gates file and the scores (TAKEN_FROM_STAGE_1), read here from disk, and nothing else: the
    World it is handed was made new in this process, from the data and the tables. The smoke's second command runs these
    same lines on the files its first command wrote, and writes nothing where the real run writes its result."""
    if not SMOKE and OUT.exists():
        say("STOP: the result file is already there. The test runs once.")
        return 2
    if not out_gates.is_file() or not all(scores_at(index).is_file() for index in INDEXES):
        say("STOP: stage 1 has not been run. Run --go gates first, on the owner's go."
            + (" (The smoke: run --smoke gates with this folder first.)" if SMOKE else ""))
        return 2
    gates_file = json.loads(out_gates.read_text(encoding="utf-8"))
    scores_of = {index: pd.read_parquet(scores_at(index)) for index in INDEXES}
    missing = not_in_the_files(gates_file, {index: list(scores.columns) for index, scores in scores_of.items()})
    if missing:
        say(f"STOP: stage 1's files do not hold what stage 2 takes from stage 1: {missing}. Nothing is run.")
        return 2
    now = plain(tables_stamp())
    changed = sorted(name for name in set(now) | set(gates_file["tables"]) if now.get(name) != gates_file["tables"].get(name))
    if changed or plain(run)["engine_tree"] != gates_file["run"]["engine_tree"]:
        say(f"STOP: a table or the engine has changed since stage 1: {changed}. Nothing is run.")
        return 2
    if not SMOKE:                                        # the smoke is run before its code is committed: there is no commit to hold it to
        moved = working_copy.changed_since(gates_file["commit"], records=False)
        if moved:
            say(f"STOP: code or a table differs between stage 1's commit ({gates_file['commit'][:7]}) and this one ({commit[:7]}): {moved}. "
                "Only records and result files may. Nothing is run.")
            return 2
        if tagged != gates_file["commit"]:
            say(f"STOP: the local tag {TAG} is {'not there' if tagged is None else 'on ' + tagged[:7]}, not on stage 1's commit "
                f"({gates_file['commit'][:7]}). Nothing is run.")
            return 2
    not_the_same = [index for index in INDEXES if file_hash(scores_at(index)) != gates_file["scores_files"][index]["sha256"]]
    if not_the_same:
        say(f"STOP: the scores file is not the one stage 1 wrote, for {not_the_same}. Nothing is run.")
        return 2
    out = {"run": run, "commit": commit, "tag": TAG, "stage": "2: the returns and every figure",
           "registration": "research/registry/ws-00.yaml, WS00-H2016",
           "stage_1": {"file": out_gates.name, "run": gates_file["run"], "commit": gates_file["commit"]}, "market_cap": MARKET_CAP,
           "corrections": gates_file["corrections"], "recorded_and_not_applied": gates_file["recorded_and_not_applied"], "tables": now,
           "said_with_the_result": list(SAID_WITH_THE_RESULT), "what_a_result_may_be_called": "a pass is SUPPORTING EVIDENCE; it is not a clean holdout",
           "indexes": {}}
    if SMOKE:
        say(f"SMOKE, stage 2 starts as a second command. The smoke's folder holds: {sorted(path.name for path in out_gates.parent.iterdir())}. "
            f"Every part stage 2 takes from stage 1 is in those files: {sum(len(found) for found in TAKEN_FROM_STAGE_1.values()) - 1} named parts "
            f"of the gates file and {len(TAKEN_FROM_STAGE_1['the scores, one file an index (panels/phase1/ws00_h2016_scores_<index>.parquet)']['columns'])} "
            f"columns of each scores file, all there.")
    for index in INDEXES:
        made = stage_run(world, index, gates_file["indexes"][index], scores_of[index], purpose=purpose, smoke=SMOKE, seed=seed_of(index),
                         blocks=blocks, block=block, started=started)
        # sector_source_confirmed: "The share of names on the fallback is reported with the result." Measured in stage 1.
        made["sector_source_of_the_scored_member_rows"] = gates_file["indexes"][index]["sector_source_of_the_scored_member_rows"]
        out["indexes"][index] = made
    out["names_the_lab_could_not_load"], out["minutes"] = dict(world.not_loaded), round((time.time() - started) / 60, 1)
    if SMOKE:                                            # the smoke writes nothing and shows no line of stage 2
        ended = smoke_ends(world, gates_file, out, started)
        say("SMOKE: " + left_on_disk(on_disk))
        return ended
    results.write_new(OUT, plain(out), default=str)                              # the result is written BEFORE a line of it is printed
    guard.assert_scratch(paths.scratch_db())
    for index in INDEXES:
        for line in stage_2_lines(index, out["indexes"][index]):
            say(line)
    say(f"THE RUN IS DONE. Wrote {OUT.name}. The result goes into the registry whatever it is. | {out['minutes']} min")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
