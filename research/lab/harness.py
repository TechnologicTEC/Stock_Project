"""
The harness (plan task 2.15; PROGRAM.md Section 5): `evaluate(feature,
config)` puts one feature through every metric of Section 6.2 and gives one
report. `write` saves it as JSON and Markdown, never over an earlier report.
A NEW feature's report is not saved by `write`: `evaluate` records the run
before any return is read and writes the report itself, into
research/workstreams/<its registry file's name>/results/ (the owner, 20 Dec 2026,
his ruling 2a on report 01c; see "ONE REPORT PER ENTRY" below).

WHAT IT REFUSES, before a single value is computed:
  - a NEW feature (purpose "new_feature") that does not run from its registry
    entry (the owner, 12 Dec 2026): an id with no entry, an entry not
    "pre-registered", a registry file with uncommitted changes, a noise seed
    another entry uses, a Label whose sign is not the entry's, or a noise
    seed, a Tier B switch or a size of noise passed by hand
    (research.lab.registry.registered; `_from_the_registry` below); and a
    run's stamp passed by hand, or a working copy that is not clean (the owner,
    14 Dec 2026, 4.4: its report and Markdown name the commit);
  - under any other purpose, any feature but the existing score's own
    (research.lab.features.existing), so no new feature skips the registry;
  - a NEW feature on a lockbox month (June 2024 on; registry phase-1.yaml,
    P1-G5), under every purpose: Phase 3's one lockbox run needs a code
    change here first (the owner, 14 Dec 2026, 6.10); and a new feature's run
    that passes a freeze other than the one Phase 3 records (none today:
    research.lab.locks.freeze_for; the owner, 14 Dec 2026);
  - any month entered before 1 September 2021 while the one-time 2016-2021
    test has no recorded result (P1-G6).
And, once a NEW feature's values are made and before its run is recorded or a
return is read: a feature with too few values in every month for any rank IC,
or with one same value for every name (the owner, 22 Dec 2026). No run is used.
The last two of the list are research.lab.locks, asked for every month first. The returns
door asks again when a return is handed out.

WHAT A NEW FEATURE'S REPORT ADDS: its registry entry, the verdict at the
registered tier (the headline at 21 trading days by both bars: at 5% for
Tier A, at 0.5% for Tier B; "not shown" where it does not clear both), and
in the S&P 500's report the FDR step's input. Tier B's bar is made in every
such run.

WHAT IT CANNOT BE GOT ROUND BY: a feature is handed a view of the panel cut
off at its day (research.lab.features.interface). One that asks for anything
later raises Lookahead, and the run stops with that error (P1-G4).

WHAT IT FLAGS: a mean rank IC of 0.10 or more, either sign, at any holding
period. The report is stamped "suspect: treat as a bug until explained" and
says it cannot be recorded as tested until the lead clears it (P1-G3).

THE BOUNDARY RULE (the owner, 4 Dec 2026): a month counts at a holding period only
if its whole hold ends before the next split starts (research.lab.calendar
.place). A month that does not is dropped, counted with the reason, and not
moved.

Returns come through the lab's one door (research.lab.returns.for_members):
total returns, the delisting rule, no return across a cut. Every report gives
a price-only figure beside the total-return headline, read through the same
door from the split-adjusted closes: a figure, no verdict (the owner, 14 Dec 2026,
1.2).

NO CHARTS: reports are tables (the owner, 14 Dec 2026).
"""
from __future__ import annotations

import dataclasses
import json
import math
import numbers
import re
from bisect import bisect_right
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from research.lab import calendar, feature_tables, locks, noise_file, placebo, registry, results, returns, stats, working_copy
from research.lab import controls as control_table      # under this name: `evaluate` has a local called controls
from research.lab.features import existing
from research.lab.features.interface import Feature, Panel

# What a trade costs a side, in basis points, by index (the owner, 7 Dec 2026: "10 basis points a side for the
# S&P 500, 20 for the S&P 400, with 10 shown beside it"; registry phase-1.yaml, decisions_added_7_dec_2026,
# costs, registered before any cost-adjusted figure was seen). The first figure is the index's own; any
# after it are shown beside it. It is not a setting of one run: an index that is not here is refused.
COST_BPS_PER_SIDE = {"sp500": (10.0,), "sp400": (20.0, 10.0)}


# A HOLD LONGER THAN THE STEP IS NOT CALIBRATED (the owner, 8 Dec 2026; registry phase-1.yaml,
# decisions_added_8_dec_2026). Gate P1-G7 did not pass at 63 trading days: of 400 random features the
# platform's t let through 0 and 9 and the Newey-West t 20 and 40, where 12 to 29 is honest. "Until it is
# settled, any figure at a hold longer than 21 trading days is reported with both t's, marked "not
# calibrated", with no verdict." So such a figure keeps its two t's and its bar, and its two verdicts are
# blank. This comes off only when P1-G7 has passed on a second run, on the owner's word.
#
# THE TWO OVERLAPPING t's LEAVE THE WRITTEN REPORT (the owner, 8 Dec 2026, later that day; registry phase-1.yaml,
# decisions_added_8_dec_2026_late_afternoon): "Take the platform's t and the Newey-West t at long holds out of
# the report; keep them in the result files only." So the report as a dict, and the JSON written from it, are
# as above. The Markdown (`markdown`) shows neither t at such a hold, nor the bar they were held to, and
# gives no verdict; the figure that is judged is the fixed offset's, in the remedy's own table.
NOT_CALIBRATED = "not calibrated"
LONG_HOLDS_CALIBRATED = False
NOT_CALIBRATED_WHY = ("gate P1-G7 (the calibration on random features) did not pass at a hold longer than the step, 8 Dec 2026: "
                      "both t's are kept in the result file with no verdict, and are left out of the written report")
LEFT_OUT = "left out"
NO_VERDICT = "no verdict"
LEFT_OUT_WHY = ("neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result "
                "file beside this report, with the bar they were held to, marked \"not calibrated\"; no verdict is taken from them")


# THE REMEDY AT A LONG HOLD (the owner, 8 Dec 2026, after the study of P1-G7's cause; registry phase-1.yaml,
# remedy_for_holds_longer_than_the_step). "At 63 and 126 trading days: only dates whose holds do not overlap.
# The offset is fixed now, before any result: holds that start in the window's first month. The other offsets
# are shown beside it, with no verdict from them. The bar is the exact Student's t at those dates less one. At
# 252 trading days: figures only. The mean IC at each offset, no t, no verdict." (research.lab.stats
# .non_overlapping.) THE WINDOW'S FIRST MONTH is the first month the run is given. The platform's t and the
# Newey-West t at a long hold stay as above in the result file: kept, "not calibrated", no verdict.
#
# THE FIXED OFFSET'S VERDICT. "It comes off only when P1-G7 has passed on a second run, on the owner's word." While
# this is False the report shows the fixed offset's mean IC, t and bar and leaves its verdict blank, marked "not
# calibrated". P1-G7's second run did not pass (at 21 trading days; its four counts at 63 and 126 were inside).
# SWITCHED ON 8 DEC 2026 WITH BOTH BARS (below), when gate P1-G8 passed at 63 and 126 trading days too. The owner:
# "Once P1-G8 passes, both bars become the harness's rule for every verdict"; the lead's reading, registered
# before the gate ran, is that the fixed offset's verdict is one of them, and it is by both bars.
NON_OVERLAPPING_VERDICT_ON = True
NON_OVERLAPPING_WHY = ("at a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's "
                       "first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates "
                       "less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and "
                       "126 trading days there are figures only")


# BOTH BARS (the owner, 8 Dec 2026; registry phase-1.yaml, decisions_added_8_dec_2026_evening, and gate P1-G8). The
# measurement on the real returns: 7.25% of sticky noise clears the Student's bar at 21 trading days on the
# 2021-24 history, where 5% is honest. "At every hold that gets a verdict, the composite must clear BOTH the
# exact Student's t bar and the t that 5% of that noise clears (same sidedness as the ordinary bar). Report both
# bars, the t, and the share of noise beyond it. ... Once P1-G8 passes, both bars become the harness's rule for
# every verdict." (research.lab.placebo.)
#
# THE LEAD'S READING, registered with it: (a) a verdict is given only where there is a noise bar for the figure.
# The harness makes one for the headline rank IC at each hold that gets a verdict: at a hold of one step on
# every month, at 63 and 126 trading days on the fixed offset. (b) The noise features take a value for exactly
# the names the feature has a value for, month by month. (c) Every other row (by split, by block, by market
# direction, by sector, sector-neutral, size-neutral, the incremental figure) is on other dates, names or values
# and has no noise bar: it keeps its t and its Student's bar and reads "no verdict: no noise bar". (d) The noise
# seed is the run's (Config.noise_seed), from a registration; with none there is no noise bar and no verdict.
# (e) The platform's t and the Newey-West t at a long hold stay as above.
#
# SWITCHED ON 8 DEC 2026: gate P1-G8 passed that evening (registry phase-1.yaml; seed 26120808; of 400 fresh
# features that clear both bars, sticky 15, 21 and 20 and plain 19, 24 and 18 at 21, 63 and 126 trading days;
# results/p1g8_placebo_bar.json). With this False the report is exactly what it was before.
BOTH_BARS_ON = True
BOTH_BARS_WHY = ("a figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of "
                 "the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, "
                 "on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no "
                 "noise bar has no verdict")
NO_NOISE_BAR = placebo.NO_NOISE_BAR


# THE ROWS SECTION 6.4 JUDGES (the owner, 11 Dec 2026; registry phase-1.yaml, decisions_added_11_dec_2026_night, and gate
# P1-G9; research/CHANGELOG.md of that night, "(e) THE LIST"). "the rows that get a noise bar and a verdict are exactly
# those PROGRAM's Tier A and Tier B rules judge; every other row is figures, no verdict." At the hold of one step
# ("on the 1-month horizon"), besides the headline: BY SPLIT, DISCOVERY AND VALIDATION ("has the predicted sign in
# discovery and validation") and THE INCREMENTAL IC ("has positive incremental IC"). Each is held to its own noise bar:
# the same sticky noise features as the headline's, scored as the row is (on the split's own months; put through the
# run's controls), on the names the feature has a value for (research.lab.placebo.sticky_row_ts). The lockbox's row,
# the sector-neutral and size-neutral figures, the rows by sector, by block and by market direction, and every row at
# a longer hold stay figures with no verdict.
#
# THE LEAD'S READING, listed for the owner with it: the headline's verdicts at 63 and 126 trading days (his rulings of 8
# Dec) are not taken away by this; Tier B's 0.5% bar is not built; a judged row keeps its mean IC and sign beside
# its verdict, and what promotion asks of it is Section 6.4's.
#
# OFF until gate P1-G9 passes: with this False the report is exactly what it was before.
#
# SWITCHED ON 11 DEC 2026: gate P1-G9 passed that night (registry phase-1.yaml; seed 26121109; of 400 fresh features
# that clear both bars, sticky 26, 16 and 21 and plain 14, 14 and 11 on the discovery, validation and incremental rows;
# results/p1g9_row_bars.json).
#
# OVERRULED ON 12 DEC 2026 (the owner; registry phase-1.yaml, decisions_added_12_dec_2026): "Overruled on the split rows and
# the incremental row: where Section 6.4 judges a row by its sign, it is judged by its sign; the noise bar is shown
# beside it, no verdict from it. Where the section asks for a bar, both bars." So these three rows are JUDGED BY THEIR
# SIGN: "has the predicted sign in discovery and validation" (the sign the feature's registration predicts; a feature
# with none has no sign to hold) and "has positive incremental IC", which reads IN THE PREDICTED DIRECTION (the owner, later
# on 12 Dec 2026: "Incremental row: 'in the predicted direction'"; it replaces the lead's reading of that morning, "to
# the letter, above zero"). THE HARNESS DOES NOT ORIENT A FEATURE: no figure is multiplied by its predicted sign, so
# for a feature predicted to be negative the row holds when its mean incremental IC is below zero. With no predicted
# sign there is no direction to hold. What promotion asks is Section 6.4's.
# Each row's Student's bar, its own noise bar and the share of the noise beyond its t stay beside it, as figures
# ("bars_beside"): NO VERDICT IS TAKEN FROM THEM. Gate P1-G9 stands as recorded: it checked the bars now shown beside.
# The switch below still decides whether those bars are made. The verdicts at 63 and 126 trading days stay ("the 63-
# and 126-day verdicts stay"), and the headline at the hold of one step is held to both bars, as before.
ROW_BARS_ON = True
ROW_BARS_WHY = ("the rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the "
                "incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky "
                "noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them")
JUDGED_SPLITS = ("discovery", "validation")
JUDGED_BY_ITS_SIGN = "judged by its sign"
# what Section 6.4 asks of a split row, and of the incremental row
THE_PREDICTED_SIGN, IN_THE_PREDICTED_DIRECTION = "the predicted sign", "in the predicted direction"
NO_VERDICT_FROM_THE_BARS = "no verdict from it: judged by its sign"

# TIER B's BAR AT 0.5% (the owner, 12 Dec 2026; registry phase-1.yaml, decisions_added_12_dec_2026, and gate P1-G10). "Build
# Tier B's 0.5% bar on about 20,000 noise features with the faster path, its calibration check registered before it
# runs. ... Where the section asks for a bar, both bars." PROGRAM.md Section 6.4, Tier B: "the same, but at the 0.5%
# two-sided critical value". THE LEAD'S READING: it is for the row Tier B asks a bar of, the headline rank IC at the
# hold of one step. BOTH BARS at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the
# |t| that 0.5% of 20,000 sticky noise features are beyond (fifty blocks of 400 from the run's seed, the first ten
# being the 4,000 of the 5% bar; of 20,000, the 100 largest). A SETTING OF THE RUN (Config.tier_b), off unless a run
# asks: it is five times the noise of an ordinary run. The 5% verdict beside it is not changed by it.
#
# OFF until gate P1-G10 passes. A run that asks for a Tier B verdict while this is False is refused, loudly.
#
# SWITCHED ON 12 DEC 2026: gate P1-G10 passed that morning (registry phase-1.yaml; seed 26121210; the S&P 500's 101
# months of January 2016 to May 2024; the Student's bar at 0.5% 2.8707, the noise bar from 20,000 sticky noise features
# 3.2405; of 4,000 fresh features that clear both bars, sticky 17 and plain 8; results/p1g10_tier_b_bar.json).
TIER_B_ON = True
TIER_B_ALPHA = placebo.TIER_B_SHARE
TIER_B_WHY = ("PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided "
              "0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the "
              "same names, months and returns (gate P1-G10)")


# HOW THE NOISE IS SCORED (the owner, 11 Dec 2026: "Build a faster path and prove it gives the same results as the exact path
# on a check registered before it runs; then use it."). "exact": the harness's own functions, one feature at a time.
# "fast": every feature of a block at once (research.lab.placebo.ics_of). The faster path is used only once gate check
# P1-C4 has passed.
#
# SWITCHED TO "fast" ON 11 DEC 2026: gate check P1-C4 passed that night (registry phase-1.yaml; seed 26121104; 400
# features on the real returns of January 2016 to May 2024; every per-date IC, t and noise bar within 1.6e-15 of the
# exact path's; results/p1c4_faster_path.json).
NOISE_PATH = "fast"


# THE HARNESS READS THE REGISTRY (the owner, 12 Dec 2026, his point 3a and his answers in session 2; registry phase-1.yaml,
# decisions_added_12_dec_2026_session_2; PROGRAM.md Section 6.4, "What an entry registers before its run"). "The harness
# reads the feature's registry entry by its id. It refuses an id with no entry, an entry not "pre-registered", or a
# registry file with uncommitted changes. It takes the tier, the predicted sign and the noise seed from the entry, and
# refuses if the Label's sign differs. It always computes Tier B's bar (20,000 noise features); the report gives the
# verdict at the registered tier."
#
# WHERE IT BITES: purpose "new_feature", anything a workstream tests. Under that purpose a noise seed, a Tier B switch or
# a size of noise passed by hand is refused: the seed is the entry's, Tier B's bar is made in every run, and the noise is
# the module's own (research.lab.placebo: 4,000 features for the 5% bar, 20,000 for Tier B's). "The other purposes accept
# only the existing score's own features (features/existing); any other feature under another purpose is refused, so no
# new feature can skip the registry." A run of the existing score keeps its settings from the run, as before.
#
# THE VERDICT AT THE REGISTERED TIER (the lead's reading, put to the owner in the hand-over of 12 Dec and not overruled): the
# headline rank IC at the hold of one step on every month, held to both bars at 5% for Tier A and at 0.5% for Tier B, for
# the index of the report. "not shown" where it does not clear both (his words); "clears both bars" where it does (the
# lead's). PROMOTION IS SECTION 6.4's: it judges the headline in the S&P 500, and asks other things of the S&P 400, which
# the S&P 400's report says beside its verdict.
#
# THE FDR STEP'S INPUT ("The report prints the FDR step's p: yes, the larger of the two p's, labelled as the FDR step's
# input, with no verdict taken from it"): Section 6.4, "One test per registered entry, its S&P 500 headline ... An entry's
# p is the larger of its Student's p and the share of the 20,000 noise features at or beyond its |t|." So it is in the
# S&P 500's report only. For an entry registered as a harness check the report says it is outside the family.
# A CLEAN WORKING COPY (the owner, 14 Dec 2026, his ruling 4.4 on report 01a): "Under "new_feature": require_clean, the commit
# in the report and its Markdown, and no run passed by hand." The working copy asked is the lab's own; the stamp
# (research.lab.engine_pin.stamp) is taken in the run, never handed in.
WORKING_COPY = working_copy.REPO
NEW_FEATURE = "new_feature"
BY_HAND =("noise_seed", "tier_b", "noise_blocks", "noise_block", "tier_b_blocks")       # what a new feature's run may not pass
NOT_SHOWN, CLEARS_BOTH = "not shown", "clears both bars"
TIER_LEVELS = {"A": placebo.SHARE, "B": TIER_B_ALPHA}
JUDGED_IN_THE_SP500 = "sp500"                                         # PROGRAM.md Section 6.4: "The headline is judged in the S&P 500 (U1)"
FDR_INPUT = ("the FDR step's input (PROGRAM.md Section 6.4): the larger of the headline's two-sided Student's p at its effective dates "
             "less one and the share of the Tier B noise features at or beyond its |t|; no verdict is taken from it")
ASKED_OF_THE_SP500 = ("the headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of")
# THE S&P 400's CLAUSE (the owner, 12 Dec 2026, session 3; it overrules the lead's reading above for that index). "The S&P 400's
# report gives what Section 6.4 asks of the S&P 400, not the headline's verdict at the tier: for every entry, whether its
# headline mean IC is on the predicted side (judged by sign); for a Tier B entry, also whether it clears both bars at 5%.
# Label it as the S&P 400's clause. The headline's verdict at the registered tier is the S&P 500's alone." So the S&P 400's
# report has no verdict at the registered tier ("verdict_at_the_registered_tier" is None there) and has
# "the_sp400s_clause"; the S&P 500's report has the verdict and no clause. The S&P 400's table of both bars is as it was:
# its 5% row is the figure a Tier B entry's clause reads.
THE_SP400S_CLAUSE = "the S&P 400's clause"
ASKED_OF_THE_SP400 = {
    "A": ("for promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the "
          "predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them"),
    "B": ("for promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason "
          "registered before its run, that it does not reverse there (its headline mean IC is on the predicted side)")}


def calibrated(horizon: int, step: int) -> bool:
    """Whether a figure at this hold may carry a verdict: a hold of one step or less, where P1-G7 passed."""
    return LONG_HOLDS_CALIBRATED or horizon <= step


def _no_verdict(found):
    """Every summary inside one holding period's part of a report (research.lab.stats.summarise), marked
    "not calibrated" with its two verdicts blank. The t's, the bar and every other figure are kept."""
    if isinstance(found, dict):
        if "significant" in found and "significant_newey_west" in found:
            found.update({"significant": None, "significant_newey_west": None, "calibration": NOT_CALIBRATED})
        for inner in found.values():
            _no_verdict(inner)
    return found


def costs_for(universe: str) -> tuple:
    """(the index's cost a side in basis points, then any figure shown beside it)."""
    if universe not in COST_BPS_PER_SIDE:
        raise ValueError(f"{universe!r} has no registered cost a side (registry phase-1.yaml, decisions_added_7_dec_2026); "
                         f"the registered ones are {', '.join(COST_BPS_PER_SIDE)}. Nothing is costed at a default.")
    return COST_BPS_PER_SIDE[universe]


@dataclass
class Config:
    """What one evaluation runs on.

    panel          the panel the feature reads (its universe is the run's)
    months         the months to evaluate (research.lab.calendar.Month)
    trading_days   the market's own trading days, covering every hold
    purpose        research.lab.locks.PURPOSES: "new_feature" for anything a workstream tests
    load_name      load_name(key) -> the name's stretches, for the returns door
    horizons       holding periods in trading days; the first is the primary one
    sectors        {(month label, key): sector}
    market_caps    {(month label, key): market cap}, for the size-neutral version
    spy_closes     SPY's fully adjusted closes by day, for the long-only figure
    factor_days    {day: {factor: that day's return in percent}} (the Kenneth French library), or None
    factor_source  what the report says of the factor files (research.lab.french.Table.source): the library, each
                   file's time of download, the known limit. A factor table given WITHOUT its download date is
                   refused: every report states it, since the library revises past values (the owner, 12 Dec 2026)
    controls      {name: Feature}: what the feature's incremental IC is measured beyond. UNDER PURPOSE "new_feature"
                   they must be the lab's four, read from the control table held to its hash
                   (research.lab.controls.from_result): any other controls, and none, are refused (the owner, 12 Dec 2026,
                   session 4)
    control_result  the result file that names the lab's control table by its hash; None: the working copy's own
                   (research.lab.controls.RESULT). A new feature's controls are held to it
    no_return      {(key, universe, month)} ruled to have no return
    noise_seed     the seed of the sticky noise features the noise bar is made from (research.lab.placebo), as
                   the run's registration names it: a whole number or its parts. None: no noise bar, and with
                   both bars switched on no verdict
    noise_blocks, noise_block   the noise features: blocks of the calibration's draw and features a block
    tier_b         True: the run asks for a Tier B verdict (PROGRAM.md Section 6.4), and the headline at the hold of
                   one step is also held to both bars at 0.5%. Refused before gate P1-G10 has passed, and with no
                   noise seed
    tier_b_blocks  the blocks of sticky noise features Tier B's noise bar is made from (fifty: 20,000 features)
    registry_folder  the registry files a new feature's entry is read from; None: the working copy's own
                   (research/registry)
    settings       the run_settings.Settings the Config was made from (run_settings sets it)
    load_price_only  load_price_only(key) -> the name's split-adjusted stretches, for the price-only figure beside the
                   headline (the owner, 14 Dec 2026, 1.2); None: the report says the figure is not computed

    UNDER PURPOSE "new_feature" noise_seed, tier_b, noise_blocks, noise_block and tier_b_blocks are NOT the run's to
    give: any of them passed by hand is refused. The seed is the registry entry's, Tier B's bar is made in every run,
    and the noise is the module's own size. And every other setting is the lab's own, exactly as run_settings makes
    it from settings run_settings.for_index made (the owner, 14 Dec 2026, 6.2; THE_LABS_OWN): anything else is refused."""
    panel: Panel
    months: list
    trading_days: list
    purpose: str
    load_name: Callable
    horizons: tuple = returns.HORIZONS
    sectors: dict = field(default_factory=dict)
    market_caps: dict = field(default_factory=dict)
    spy_closes: object = None
    factor_days: dict | None = None
    factor_source: dict | None = None
    controls: dict = field(default_factory=dict)
    no_return: frozenset = frozenset()
    step: int = 21                           # the monthly grid, in trading days
    min_names: int = stats.MIN_NAMES
    registry: Path | None = None
    freeze: str | None = None
    run: dict | None = None                  # the run's stamp (research.lab.engine_pin.stamp); None: taken now. Refused under "new_feature"
    noise_seed: object = None
    noise_blocks: int = placebo.BLOCKS
    noise_block: int = placebo.BLOCK
    tier_b: bool = False
    tier_b_blocks: int = placebo.TIER_B_BLOCKS
    registry_folder: Path | None = None
    control_result: Path | None = None
    settings: object = None                  # the run_settings.Settings this was made from; a new feature's run is held to them
    refused_names: dict | None = None        # {key: reason}: the loader's own record of the names the price door refused (4.6)
    load_price_only: Callable | None = None  # load_price_only(key) -> the name's split-adjusted stretches, for the price-only figure (1.2)


# A PRICE-ONLY HEADLINE BESIDE THE TOTAL-RETURN ONE (the owner, 14 Dec 2026, his ruling 1.2 on report 01a): "Every report
# gives a price-only headline beside the total-return one: a figure, no verdict. One line in Section 6.2." His standing
# decision of 10 Dec 2026: "total return as the main figure, price-only beside it". The figure is the headline's rank IC at
# the hold of one step, on the months that count there and the same names and values, with each return read from the
# split-adjusted closes (the loader's `load_price_only`, as the WS00-H2016 run read them). No bar and no verdict.
PRICE_ONLY_WHAT = ("the headline rank IC at the hold of one step, on the same months, names and values, with each return read "
                   "from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no "
                   "verdict (the owner, 14 Dec 2026, his ruling 1.2)")
NO_PRICE_ONLY_LOADER = "the run's Config hands no price-only loader (a Config built by hand)"
NO_HOLD_OF_ONE_STEP = "the run has no hold of one step"


# THE NAMES THE DOOR REFUSED (the owner, 14 Dec 2026, his ruling 4.6 on report 01a): "Every report lists the names the door
# refused, with the reasons; under "new_feature" any reason but "no price file" stops the run." The record is the
# loader's own (run_settings.Settings.not_loaded, handed on as `refused_names`): a name with no price file, and a name the
# door raised an error for (a ruling that no longer matches its file, traded days missing, a file that cannot be read).
NO_PRICE_FILE = "no price file"
STOPS_A_NEW_FEATURES_RUN = 'under "new_feature" any reason but "no price file" stops the run before anything is computed'
NO_RECORD_OF_REFUSED_NAMES = "the run's loader keeps no record of the names the price door refused (a Config built by hand)"


class NamesRefused(ValueError):
    """A new feature's run with a name the price door refused for a reason other than "no price file". Nothing was
    computed."""


class ValuesRefused(ValueError):
    """A new feature's values with one that is not a number, an infinite one, or a repeated key (the owner, 14 Dec 2026, his
    answer on 4.12: "under "new_feature" a value that is not a number, an infinite value or a repeated key is
    refused"). The run stops at the month where it is found; no report is made."""


class TooFewValues(ValueError):
    """A new feature whose values alone mean no month can give a rank IC: in every month, fewer names with a value than the
    harness's minimum, or one same value for all of them (the owner, 22 Dec 2026). Refused before the run's record is written,
    so no run is used, and before any return is read."""


def _refused_values(values: pd.Series) -> list[str]:
    """[what is wrong with one month's values of a new feature]. [] where nothing is. A blank (None, NaN) is no value,
    as before: the name is left out and counted. A number is a real number, and true and false are read as 1 and 0, as
    pandas reads them (the lead's reading); text is never a number, "1.5" included (the lead's reading)."""
    wrong = []
    repeated = sorted({str(key) for key in values.index[values.index.duplicated()]})
    if repeated:
        wrong.append(f"repeated keys: {', '.join(repeated[:10])}" + (f" and {len(repeated) - 10} more" if len(repeated) > 10 else ""))
    for key, value in values.items():
        if value is None or value is pd.NA or (isinstance(value, (float, np.floating)) and value != value):
            continue
        if isinstance(value, (bool, np.bool_)):
            continue
        if not isinstance(value, numbers.Real):
            wrong.append(f"{key}: not a number ({value!r})")
        elif not math.isfinite(value):
            wrong.append(f"{key}: infinite ({value!r})")
    return wrong


_DEFAULTS = {field.name: field.default for field in dataclasses.fields(Config)}

# A NEW FEATURE'S SETTINGS ARE THE LAB'S OWN (the owner, 14 Dec 2026, his ruling on 6.2, 4.3, 4.2, 1.3 and 6.7 of report 01a):
# "Under "new_feature" a run's Config is exactly what run_settings makes: the protocol's months (months_in()), the four
# holds, a step of 21, the default minimum of names, and the working copy's own registry folder, control result, SPY
# closes, factor table, sectors, market caps and loader. Anything else is refused, not stamped. A feature whose data
# starts late still runs on every month; months with too few names drop out and its coverage says so."
#
# HOW IT IS READ. The Config names the settings it was made from (`settings`): they must be ones run_settings.for_index
# made (`is_the_labs_own`; the working copy's own tables; no copy of them), of the run's index. Every other setting of the
# Config is then held to them, one by one: the same object where the settings hold it (the days, the two loaders, the
# sectors, the market caps, the months with no return, SPY's closes, the factor table, the controls), equal where it is a
# value (the months, which must be months_in(); the control result), and the module's own where the settings hold none
# (the four holds in order, the step of 21, the minimum of names, no registry folder and no lock file passed). The panel
# must be the settings'
# members for those months, with no source or the lab's own. Its tables are the feature's own data (Section 6.1), but for the
# lab's two (research.lab.feature_tables), which must be the lab's own, value for value (the owner, 23 Dec 2026). The
# noise settings are the registry entry's (BY_HAND), the freeze the recorded one, and the stamp the run's own. Each of
# Config's settings is in exactly one of those lists; a test holds it so.
THE_LABS_OWN = ("settings", "panel", "months", "trading_days", "load_name", "horizons", "step", "min_names", "sectors", "market_caps",
                "no_return", "spy_closes", "factor_days", "factor_source", "controls", "control_result", "registry_folder", "registry",
                "refused_names", "load_price_only")


class NotTheLabsSettings(RuntimeError):
    """A new feature's run whose Config is not exactly what run_settings makes from the lab's own settings (the owner, 14 Dec
    2026, 6.2). Nothing was computed."""


def _not_the_labs_own(config: "Config") -> list[str]:
    """[each setting of a new feature's Config that is not the lab's own, with what it should be]. [] where none."""
    from research.lab import run_settings

    own = config.settings
    if not isinstance(own, run_settings.Settings) or not own.is_the_labs_own():
        return ["settings (a new feature's Config is made by run_settings.for_index(index).config: the working copy's own tables, "
                "the object itself and no copy)"]
    if own.index != config.panel.universe:
        return [f"settings (the {own.index}'s, for a run of the {config.panel.universe})"]
    wrong = []

    def held(name: str, same: bool, should: str) -> None:
        if not same:
            wrong.append(f"{name} ({should})")

    factors = own.factors()
    controls = own.controls()
    held("months", list(config.months) == own.months_in(), "the protocol's: months_in(), every discovery and validation month")
    held("horizons", tuple(config.horizons) == tuple(returns.HORIZONS), f"the four, {', '.join(map(str, returns.HORIZONS))}, in that order")
    held("step", config.step == _DEFAULTS["step"], f"{_DEFAULTS['step']} trading days")
    held("min_names", config.min_names == stats.MIN_NAMES, f"{stats.MIN_NAMES} names, the default")
    held("trading_days", config.trading_days is own.days, "the settings' own")
    held("load_name", config.load_name == own.load_name, "the settings' own loader")
    held("load_price_only", config.load_price_only == own.load_price_only, "the settings' own price-only loader")
    held("sectors", config.sectors is own.sectors, "the settings' own")
    held("market_caps", config.market_caps is own.market_caps, "the settings' own")
    held("no_return", config.no_return is own.no_return, "the settings' own")
    held("spy_closes", config.spy_closes is own.spy_closes(), "the settings' own")
    held("factor_days", config.factor_days is (None if factors is None else factors.days), "the settings' own")
    held("factor_source", config.factor_source is (None if factors is None else factors.source), "the settings' own")
    held("controls", config.controls is controls or (own.control_table is None and type(config.controls) is dict and not config.controls),
         "the settings' own: the lab's four from its control table")
    held("control_result", config.control_result == own.control_result, "the settings' own")
    held("registry_folder", config.registry_folder is None, "none passed: the working copy's own registry")
    held("registry", config.registry is None, "none passed: the working copy's own")
    held("refused_names", config.refused_names is own.not_loaded, "the settings' own record of the names the door refused")
    panel = config.panel
    held("panel", (panel.universe == own.index and list(panel.months.values()) == list(config.months)
                   and panel.members == {month.label: list(own.members[month.label]) for month in config.months}
                   and (panel.source is None or panel.source is own._source)),
         "the settings' members for the run's months, with no source or the lab's own")
    return wrong


# THE SETTINGS ARE READ FROM THE FILES AGAIN AT THE RUN (the owner, 20 Dec 2026, his ruling 2c on report 01c): "the harness
# builds the lab's settings from the files itself at the run and refuses a Config that differs. The report prints a digest
# of the membership table it ran on." The list above holds a Config to the settings it was made from; this holds those
# settings to the files, by value (research.lab.run_settings.differs), since a Settings can be changed in place. And the
# run is made on the settings read here, not on the ones handed in: what was checked is what is used.
def _read_from_the_files(config: "Config") -> tuple["Config", list[str]]:
    """(the run's Config, made from settings just read from the lab's files, with the feature's own tables and the lab's
    source where the Config had one; what of the settings handed in differs from the files)."""
    from research.lab import run_settings

    fresh = run_settings.for_index(config.panel.universe)
    wrong = run_settings.differs(config.settings, fresh)
    if wrong:
        return config, wrong
    tables = dict(config.panel.tables)
    for name in (name for name in feature_tables.NAMES if name in tables):       # the lab's two, made again here (the owner, 23 Dec 2026)
        ours = fresh.lab_table(name).frame
        if not tables[name].equals(ours):
            wrong.append(f"the table {name} (not the lab's own: pass settings.lab_tables({name!r}), or give a table of your own another name)")
        tables[name] = ours
    if wrong:
        return config, wrong
    source = None if config.panel.source is None else fresh.source()
    made = fresh.config(fresh.months_in(), purpose=NEW_FEATURE, source=source, tables=tables)
    return dataclasses.replace(made, freeze=config.freeze), []


def _labs_tables(config: "Config") -> list[dict]:
    """What the report says of each of the lab's two tables a new feature's run was handed (the owner, 23 Dec 2026: "each held to
    its hash ... The SIC table carries limit WS00-L1 into the report"): its name, file, hash, rows and known limit. []
    where it was handed neither, and for a run of the existing score."""
    if config.purpose != NEW_FEATURE:
        return []
    return [dict(config.settings.lab_table(name).about) for name in feature_tables.NAMES if name in config.panel.tables]


def _refuse_the_settings(name: str, wrong: list[str]) -> None:
    if wrong:
        raise NotTheLabsSettings(f"{name}: under {NEW_FEATURE!r} a run's Config is exactly what run_settings makes from the lab's own "
                                 f"settings (the owner, 14 Dec 2026, 6.2). Not the lab's own: {'; '.join(wrong)}. Make it with "
                                 f"settings = run_settings.for_index(index) and settings.config(settings.months_in(), purpose="
                                 f"{NEW_FEATURE!r}). Nothing is run.")


def compounded(factor_days: dict, entry: date, exit_day: date) -> dict:
    """{factor: its return in percent over the hold}: the daily returns after `entry` up to and including
    `exit_day`, compounded."""
    out: dict[str, float] = {}
    for day in sorted(day for day in factor_days if entry < day <= exit_day):
        for name, value in factor_days[day].items():
            out[name] = out.get(name, 1.0) * (1.0 + value / 100.0)
    return {name: (grown - 1.0) * 100.0 for name, grown in out.items()}


def _spy_return(closes, entry: date, exit_day: date) -> float | None:
    if closes is None or entry not in closes.index or exit_day not in closes.index or not closes[entry]:
        return None
    return (float(closes[exit_day]) / float(closes[entry]) - 1.0) * 100.0


def _price_only_headline(part: pd.DataFrame | None, config: Config) -> dict:
    """The price-only figure beside the headline (the owner, 14 Dec 2026, 1.2): the rank IC at the hold of one step on the
    rows that count there (`part`, the headline's, with the feature's values), each return read again through the
    returns door from the split-adjusted closes. A figure: no bar, no verdict.

    part   the headline's rows at the hold of one step; None where the run has no such hold"""
    out = {"what": PRICE_ONLY_WHAT, "hold": config.step, "verdict": NO_VERDICT}
    if config.load_price_only is None:
        return {**out, "computed": False, "why": NO_PRICE_ONLY_LOADER}
    if part is None:
        return {**out, "computed": False, "why": NO_HOLD_OF_ONE_STEP}
    rows = part.drop(columns=["ret"])
    if len(rows):
        got = returns.for_members(rows.rename(columns={"date": "entry"}), config.load_price_only, config.trading_days, config.step,
                                  purpose=config.purpose, registry=config.registry, freeze=config.freeze, no_return=config.no_return)
        rows["ret"] = pd.to_numeric(pd.Series(list(got["return_pct"]), index=rows.index), errors="coerce")
    else:
        rows["ret"] = pd.Series(dtype="float64")
    ics = stats.ic_by_date(rows, min_names=config.min_names)
    summary = stats.summarise(ics, step=config.step, horizon=config.step)
    settings = config.settings
    refused = getattr(settings, "not_loaded_price_only", None)
    keys = set(rows["key"])
    return {**out, "computed": True, "mean": summary["mean"], "t": summary["t"], "n_dates": summary["n_dates"],
            "n_dates_eff": summary["n_dates_eff"],
            "names_with_a_value_and_a_return": int((rows["value"].notna() & rows["ret"].notna()).sum()),
            "names_the_door_refused": None if refused is None else {key: reason for key, reason in sorted(refused.items()) if key in keys}}


def _noise_ts(table: pd.DataFrame, part: pd.DataFrame, config: Config, horizon: int) -> list | None:
    """The t of every sticky noise feature at one hold, scored on the names the feature has a value for and on
    this hold's own returns; None where no noise bar is made (both bars switched off, no seed, or a hold that
    gets no verdict).

    table   every name of every month of the run, with the feature's value
    part    the rows of the months that count at this hold, with their returns"""
    if not BOTH_BARS_ON or config.noise_seed is None or not placebo.gets_a_verdict(config.step, horizon):
        return None
    labels = [month.label for month in config.months]
    valued = table[table["value"].notna()]
    members = {label: [] for label in labels}
    for label, keys in valued.groupby("month", sort=False)["key"]:
        members[label] = list(keys)
    rows = part[part["value"].notna()][["month", "date", "key", "ret"]]
    more = {} if NOISE_PATH == "exact" else {"path": NOISE_PATH}          # the exact path is the call as it was written on 8 Dec
    return placebo.sticky_ts(config.noise_seed, labels, members, rows, first_month=labels[0], step=config.step, horizon=horizon,
                             blocks=config.noise_blocks, block=config.noise_block, min_names=config.min_names, **more)


def _tier_b(found: dict, table: pd.DataFrame, part: pd.DataFrame, config: Config, horizon: int) -> list | None:
    """THE HEADLINE HELD TO BOTH BARS AT 0.5% (Tier B), at a hold of one step or less, for a run that asks: the
    figures go under "tier_b" beside the 5% verdict, which is not changed. The noise bar is made from
    `config.tier_b_blocks` blocks of the run's sticky noise features, scored on the names the feature has a value
    for and on this hold's own returns, as the 5% bar's are. The answer is those noise features' t's (the FDR step's
    input reads them), or None where no Tier B figure is made."""
    if not config.tier_b or horizon > config.step:
        return None
    labels = [month.label for month in config.months]
    valued = table[table["value"].notna()]
    members = {label: [] for label in labels}
    for label, keys in valued.groupby("month", sort=False)["key"]:
        members[label] = list(keys)
    rows = part[part["value"].notna()][["month", "date", "key", "ret"]]
    more = {} if NOISE_PATH == "exact" else {"path": NOISE_PATH}
    ts = placebo.sticky_ts(config.noise_seed, labels, members, rows, first_month=labels[0], step=config.step, horizon=horizon,
                           blocks=config.tier_b_blocks, block=config.noise_block, min_names=config.min_names, **more)
    students = stats.students_t_bar(found["n_dates_eff"] - 1, alpha=TIER_B_ALPHA)
    found["tier_b"] = {**placebo.judged(found["t"], students, ts, share=TIER_B_ALPHA), "seed": config.noise_seed, "alpha": TIER_B_ALPHA}
    return ts


def _row_noise(table: pd.DataFrame, part: pd.DataFrame, config: Config, horizon: int, split_of: dict, control_columns: list) -> dict | None:
    """The noise for the rows Section 6.4 judges, at a hold of one step or less: {"every month": the headline's t's,
    "group:discovery" and "group:validation" where the run has such months, "incremental" where it has controls}, from
    ONE draw of the sticky noise features (research.lab.placebo.sticky_row_ts). None where the rows' bars are switched
    off, there is no seed, or the hold is longer than the step."""
    if not (BOTH_BARS_ON and ROW_BARS_ON) or config.noise_seed is None or horizon > config.step:
        return None
    labels = [month.label for month in config.months]
    valued = table[table["value"].notna()]
    members = {label: [] for label in labels}
    for label, keys in valued.groupby("month", sort=False)["key"]:
        members[label] = list(keys)
    rows = part[part["value"].notna()][["month", "date", "key", "ret", *control_columns]]
    present = set(split_of.values())
    return placebo.sticky_row_ts(config.noise_seed, labels, members, rows, step=config.step, horizon=horizon, group_of=split_of,
                                 groups=tuple(name for name in JUDGED_SPLITS if name in present), controls=control_columns,
                                 blocks=config.noise_blocks, block=config.noise_block, min_names=config.min_names, path=NOISE_PATH)


def _by_its_sign(found: dict, noise_ts: list, config: Config, *, asks: str, predicted_sign) -> None:
    """One row Section 6.4 judges by its sign (the owner, 12 Dec 2026): what is judged is the sign of its mean IC. Its
    Student's bar, its own noise bar from `noise_ts` and the shares of the noise beyond them go beside it as figures
    ("bars_beside"), and no verdict is taken from them: the row's two verdicts by a bar stay blank.

    asks   the words of the row: THE_PREDICTED_SIGN for a split row, IN_THE_PREDICTED_DIRECTION for the incremental
           row. Both hold when the mean IC is on the side the feature's registration predicts (the mean times the
           predicted sign is above zero); None where it predicts no sign. The harness does not orient a feature."""
    figures = placebo.judged(found["t"], found["t_bar"], noise_ts)
    figures.pop("clears_both")
    found["bars_beside"] = {**figures, "seed": config.noise_seed}
    mean = found["mean"]
    holds = None if mean is None or predicted_sign is None else bool(mean * predicted_sign > 0)
    found.update({"significant": None, "significant_newey_west": None, "verdict": JUDGED_BY_ITS_SIGN,
                  "sign": {"asks": asks, "predicted_sign": predicted_sign, "mean": mean, "holds": holds}})


def _summary(ics: dict, config: Config, horizon: int, noise_ts: list | None = None, headline: bool = False) -> dict:
    """One per-date series summarised; at a hold longer than the step, with the remedy beside it: the dates
    whose holds do not overlap, counted from the window's first month.

    With both bars switched on, the figure's verdict is by both where it has a noise bar (`headline`, with the
    noise features' t's), and blank, marked "no verdict: no noise bar", anywhere else."""
    out = {**stats.summarise(ics, step=config.step, horizon=horizon), "by_date": {day: ics[day] for day in sorted(ics)}}
    judged_here = headline and noise_ts is not None
    if BOTH_BARS_ON and calibrated(horizon, config.step):
        if judged_here:
            out["both_bars"] = {**placebo.judged(out["t"], out["t_bar"], noise_ts), "seed": config.noise_seed}
            out["significant"] = out["both_bars"]["clears_both"]
            out["significant_newey_west"] = placebo.clears_both(out["t_newey_west"], out["t_bar"], out["both_bars"]["noise_bar"])
        else:
            out.update({"significant": None, "significant_newey_west": None, "verdict": NO_NOISE_BAR})
    apart = stats.non_overlapping(ics, first_month=config.months[0].label, step=config.step, horizon=horizon)
    if apart is not None:
        fixed = apart["by_offset"][apart["fixed_offset"]]
        if apart["t_given"] and BOTH_BARS_ON:
            if judged_here:
                apart["both_bars"] = {**placebo.judged(fixed["t"], fixed["t_bar"], noise_ts), "seed": config.noise_seed}
                fixed["significant"] = apart["both_bars"]["clears_both"]
            else:
                fixed["significant"] = None
                apart["verdict"] = NO_NOISE_BAR
        elif apart["t_given"] and not NON_OVERLAPPING_VERDICT_ON:
            fixed["significant"] = None
            apart["calibration"] = NOT_CALIBRATED
        out["non_overlapping"] = apart
    return out


def _no_noise_bar(found):
    """With both bars switched on: every summary inside one holding period's part of a report that has no
    noise bar (the rows by split, by block and by market direction, which research.lab.stats.by_group makes)
    keeps its t and its Student's bar and loses its verdict. A summary already marked "not calibrated" (a
    long hold) is left as it is."""
    if isinstance(found, dict):
        if ("significant" in found and "significant_newey_west" in found and "both_bars" not in found and "bars_beside" not in found
                and found.get("calibration") != NOT_CALIBRATED):
            found.update({"significant": None, "significant_newey_west": None, "verdict": NO_NOISE_BAR})
        for inner in found.values():
            _no_noise_bar(inner)
    return found


INCREMENTAL_LEFT_OUT = "a name that lacks any of the controls is left out of this row; nothing is filled in"


def _measured_on(frame: pd.DataFrame, ics: dict) -> dict:
    """What a row of ICs is measured on: {"months": the dates that have an IC, "name_months": the names on those dates
    with a value and a return, "names_a_month": their average a month}. Counts, with no pass mark."""
    rows = frame[frame["date"].isin(list(ics)) & frame["value"].notna() & frame["ret"].notna()] if len(frame) else frame
    months = len(ics)
    return {"months": months, "name_months": int(len(rows)), "names_a_month": (len(rows) / months) if months else None}


def _why_blank(rows: pd.DataFrame, min_names: int) -> str:
    """Why one sector has a rank IC in no month (project decision, 23 Dec 2026): the reasons, each with its count of the
    months the sector has a name in. Read from the names that have both a value and a return, as the IC is
    (research.lab.stats.rank_ic). A row that has a figure is never asked."""
    few, one_value, one_return, most = 0, 0, 0, 0
    months = 0
    for _, names in rows.groupby("date", sort=True):
        months += 1
        both = names[["value", "ret"]].apply(pd.to_numeric, errors="coerce").dropna()
        if len(both) < min_names:
            few, most = few + 1, max(most, len(both))
        elif both["value"].nunique() < 2:
            one_value += 1
        else:
            one_return += 1
    reasons = [(few, f"fewer than {min_names} of its names have both a value and a return (the most is {most})"),
               (one_value, "its names all have the same value, so there is nothing to rank"),
               (one_return, "its names all have the same return, so there is nothing to rank")]
    return "; ".join(f"in {'each' if count == months else count} of its {months} months {why}" for count, why in reasons if count)


def _blank_lines(got: dict) -> list[str]:
    """The line under a stability table that says why its blank by-sector rows are blank; none where no row is."""
    blank = [f"sector: {name}: {found['why_blank']}" for name, found in got["by_sector"].items() if found.get("why_blank")]
    return ["", f"Blank because there is no rank IC: {'. '.join(blank)}."] if blank else []


def _measured_on_words(found: dict) -> str:
    average = "-" if found["names_a_month"] is None else f"{found['names_a_month']:.0f}"
    return f"{found['months']} months and {found['name_months']} name-months ({average} names a month on average)"


def _from_the_registry(feature: Feature, config: Config) -> tuple[Config, dict | None]:
    """(the Config the run is made with, the feature's registry entry), before anything is computed.

    Purpose "new_feature": the entry is read by the Label's id (research.lab.registry.registered, with everything it
    refuses), the Label's sign must be the entry's, and the run is made on the entry's noise seed, with Tier B's bar
    and the module's own size of noise. Any of those passed by hand is refused, and so is a run without the hold of
    one step, where the tier is judged. Its controls must be the lab's four, read from the control table held to the
    hash its result names: any other controls, and none, are refused (research.lab.controls.require_the_table).

    Any other purpose: only one of the existing score's own features (research.lab.features.existing.is_own). The
    Config is the run's, as given, and there is no entry."""
    if config.purpose not in locks.PURPOSES:
        raise ValueError(f"unknown purpose {config.purpose!r}; the lab knows {', '.join(locks.PURPOSES)}")
    name = feature.label.id
    if config.purpose == NEW_FEATURE:
        # THE FREEZE (the owner, 14 Dec 2026, 4.1 and 6.7 on report 01a): "Under "new_feature" any freeze is refused, at the
        # returns door and in the harness, until Phase 3 records one in one place". The run is made with the recorded one.
        config = dataclasses.replace(config, freeze=locks.freeze_for(NEW_FEATURE, config.freeze))
    if config.purpose != NEW_FEATURE:
        if not existing.is_own(feature):
            raise registry.NotRegistered(f"{name}: the purpose {config.purpose!r} accepts only the existing score's own features "
                                         f"(research.lab.features.existing). Any other feature is run under {NEW_FEATURE!r}, from its "
                                         "registry entry. Nothing is run.")
        return config, None
    defaults = {field.name: field.default for field in dataclasses.fields(Config)}
    by_hand = [part for part in BY_HAND if getattr(config, part) != defaults[part]]
    if by_hand:
        raise registry.NotRegistered(f"{name}: {', '.join(by_hand)} passed by hand. A new feature's noise seed is its registry entry's, "
                                     "Tier B's bar is made in every run, and the noise is the lab's own size. Nothing is run.")
    if config.run is not None:
        raise registry.NotRegistered(f"{name}: the run's stamp (run) passed by hand. A new feature's run takes its own stamp "
                                     "(research.lab.engine_pin.stamp) and its commit from a clean working copy (the owner, 14 Dec 2026). Nothing is run.")
    if config.step not in config.horizons:
        raise registry.NotRegistered(f"{name}: the run has no hold of {config.step} trading days, where a feature's tier is judged "
                                     f"(its holds: {', '.join(map(str, config.horizons))}). Nothing is run.")
    _refuse_the_settings(name, _not_the_labs_own(config))        # exactly what run_settings makes (the owner, 14 Dec 2026, 6.2)
    entry = registry.registered(name, config.registry_folder)
    if feature.label.expected_sign != entry["predicted_sign"]:
        raise registry.NotRegistered(f"{name}: the Label's expected sign is {feature.label.expected_sign!r} and the registry entry's "
                                     f"predicted sign is {entry['predicted_sign']:+d}. They must be the same. Nothing is run.")
    config, wrong = _read_from_the_files(config)                 # and what the files hold, read at the run (the owner, 20 Dec 2026, 2c)
    _refuse_the_settings(name, wrong)
    # THE CONTROLS (the owner, 12 Dec 2026, session 4; PROGRAM.md Section 6.4): "Under "new_feature", the harness refuses a
    # run whose controls are not the control table held to its hash: no other controls, and not none."
    control_table.require_the_table(config.controls, config.control_result, config.panel.universe, who=name)
    made = dataclasses.replace(config, noise_seed=entry["noise_seed"], tier_b=True, noise_blocks=placebo.BLOCKS, noise_block=placebo.BLOCK,
                               tier_b_blocks=placebo.TIER_B_BLOCKS)
    return made, entry


def _verdict_at_the_registered_tier(report: dict, entry: dict, config: Config) -> dict | None:
    """The headline at the hold of one step, held to both bars at the registered tier's level: 5% for Tier A (the
    figures the report has under "both_bars"), 0.5% for Tier B (under "tier_b"). THE S&P 500's ALONE (the owner, 12 Dec
    2026, session 3): None in any other index's report, which gives the S&P 400's clause instead."""
    if report["universe"] != JUDGED_IN_THE_SP500:
        return None
    ic = report["by_horizon"][config.step]["ic"]
    tier = entry["tier"]
    held = ic["both_bars"] if tier == "A" else ic["tier_b"]
    return {"tier": tier, "level": TIER_LEVELS[tier], "hold": config.step,
            "judged": f"the headline rank IC at {config.step} trading days, on every month, held to both bars",
            "t": held["t"], "students_bar": held["students_bar"], "noise_bar": held["noise_bar"],
            "noise_features_with_a_t": held["noise_features_with_a_t"], "clears_both": held["clears_both"],
            "reads": CLEARS_BOTH if held["clears_both"] else NOT_SHOWN,
            "in_this_index": {"index": report["universe"], "section_6_4": ASKED_OF_THE_SP500}}


def _sp400s_clause(report: dict, entry: dict, config: Config) -> dict | None:
    """THE S&P 400's CLAUSE: what PROGRAM.md Section 6.4 asks of the S&P 400, in the S&P 400's report (None in the
    S&P 500's). For every entry: whether its headline mean IC at the hold of one step is on the predicted side, judged
    by its sign (the mean times the predicted sign is above zero; None where there is no mean). For a Tier B entry
    also: whether that headline clears both bars at 5%. No verdict at the tier is given in this index."""
    if report["universe"] == JUDGED_IN_THE_SP500:
        return None
    ic = report["by_horizon"][config.step]["ic"]
    tier, mean = entry["tier"], ic["mean"]
    out = {"label": THE_SP400S_CLAUSE, "index": report["universe"], "tier": tier, "hold": config.step, "section_6_4": ASKED_OF_THE_SP400[tier],
           "predicted_sign": entry["predicted_sign"], "mean": mean,
           "on_the_predicted_side": None if mean is None else bool(mean * entry["predicted_sign"] > 0)}
    if tier == "B":
        out["clears_both_at_5_percent"] = ic["both_bars"]["clears_both"]
    return out


# A HEADLINE WITH NO t (the owner, 22 Dec 2026, his word on the crash): "a. When a feature's values alone mean no month can give
# an IC (by the harness's own minimum count of names a month), the run is refused before its record is written, so no run
# is used. Only the values are counted; no return is read. b. Otherwise a report with no headline t is written whole,
# Markdown included, and says why. It enters the FDR family with a p of 1, never left out. The same is checked for the S&P
# 400's report." Until then such an S&P 500 report stopped while its Markdown was written, after the run had been counted.
A_P_OF_1 = "The entry enters the FDR family with a p of 1, never left out (the owner, 22 Dec 2026)"


def _refuse_too_few_values(name: str, table: pd.DataFrame, config: Config) -> None:
    """TooFewValues where no month of the run has as many names with a value as a rank IC needs and two different values
    among them (the owner, 22 Dec 2026: "when no month has at least 20 names with a value and at least two different values
    among them, the run is refused before its record is written, and no run is used"). A blank is no value. `table` holds
    the feature's values and no return."""
    by_month = table.groupby("month")["value"]
    names, different = by_month.count(), by_month.nunique()
    if ((names >= config.min_names) & (different >= 2)).any():
        return
    most = int(names.max())
    why = (f"the most in any month is {most}" if most < config.min_names else
           f"in each month with that many ({int((names >= config.min_names).sum())}) every name has the same value")
    raise TooFewValues(f"{name}: no month can give a rank IC: one needs {config.min_names} names with a value and at least two different "
                       f"values among them, and {why}, over the run's {len(config.months)} months. No record is written, so no run is "
                       "used, and no return was read (the owner, 22 Dec 2026). Nothing is run.")


def _no_headline_t(ic: dict, config: Config) -> str | None:
    """Why the headline has no t, in words; None where it has one."""
    if ic["t"] is not None:
        return None
    at = f"at {config.step} trading days"
    if ic["n_dates"] == 0:
        return (f"no month has a rank IC {at}: in each, fewer than {config.min_names} names have both a value and a return, or the values "
                "(or the returns) are all the same")
    if ic["n_dates"] == 1:
        return f"1 month has a rank IC {at}, and a t needs two"
    return f"the rank IC is the same in each of the {ic['n_dates']} months that have one {at}, so it has no spread to make a t from"


def _fdr_input(report: dict, entry: dict, config: Config, tier_b_ts: list | None) -> dict:
    """What the FDR step is handed for this entry (PROGRAM.md Section 6.4): the larger of the headline's two-sided
    Student's p and the share of the Tier B noise features at or beyond its |t|. In the S&P 500's report only: the
    step's test is the entry's S&P 500 headline. No verdict is taken from it here. A headline with no t has a p of 1,
    with the reason under "why"."""
    out = {"what_it_is": FDR_INPUT, "outside_the_family": entry["harness_check"]}
    if report["universe"] != JUDGED_IN_THE_SP500:
        return {**out, "p": None, "why": "the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in "
                                         "the S&P 500's report"}
    ic = report["by_horizon"][config.step]["ic"]
    students = stats.students_p(ic["t"], None if ic["n_dates_eff"] is None else ic["n_dates_eff"] - 1)
    share = placebo.share_at_or_beyond(tier_b_ts or [], ic["t"])
    figures = {"t": ic["t"], "students_p": students, "share_of_noise_at_or_beyond_the_t": share,
               "noise_features_with_a_t": sum(one is not None for one in tier_b_ts or [])}
    if students is None or share is None:
        why = report["no_headline_t"] or "one of the two p's cannot be made (the figures are beside this)"
        return {**out, "p": 1.0, **figures, "why": why if entry["harness_check"] else f"{why}. {A_P_OF_1}"}
    return {**out, "p": max(students, share), **figures}


# ONE REPORT PER ENTRY (the owner, 14 Dec 2026, his ruling 4.5 on report 01a): "One report per entry: the harness refuses a
# second run of an entry that has one; a run again is on the lead's recorded word only." His answer that day on how the
# word is read: "a dated block runs_again_<date> in a lead's registry file ... one line per entry and index with my
# words, the reason and the earlier report's new name, read only from a lead's file that git shows committed"
# (research.lab.registry.runs_again). A new feature's report is named <ENTRY-ID>_<index> by `write`. The entry has had a
# run in an index for each such report under research/workstreams/ of the working copy (a renamed earlier one,
# <ENTRY-ID>_<index>_runN.json, included) or in git's history (one added and since renamed or deleted still counts), and
# for a run the harness made earlier in this process. Each line of the lead's word allows one more run, and the earlier
# report must be where the line says, under its new name.
#
# THE RUN'S RECORD (the owner, 20 Dec 2026, his ruling 2a on report 01c): "evaluate records the run before any figure is
# computed, and writes the report itself, to research/workstreams/ws_XX/results/ only. A run that stops partway counts as
# a run." The folder is the one named by the entry's registry file: ws_06.yaml writes into
# research/workstreams/ws_06/results/ (and a lead's phase-1.yaml into research/workstreams/phase-1/results/). Once every
# refusal that runs nothing has passed and the feature's values are made, and before the first return is read, the run
# writes its record there, <ENTRY-ID>_<index>_record<N>.json for its run N, through the results door, which never writes
# over a file: two runs started together cannot both write record 1. Then, at the end, the report. A record counts as a
# run, whether or not its report was ever written, kept or committed; on disk under research/workstreams/ or in git's
# history, the reflog included (a commit taken back with `git reset` is still found). `write` refuses a new feature's
# report: it is written once, by the run, to its one place.
_RUNS: dict = {}                                 # {(entry id, index): the runs made of it in this process}
# Its words since 23 Dec 2026 (the owner, on place 6 of the eight of 22 Dec): until then a record said "before any figure is
# computed", and the feature's values are made before it. Records already written stay as they are.
RECORD_WHAT = ("the record of a new feature's run, written by the harness before any return is read; the feature's values are made before it "
               "(the owner, 20 Dec 2026, his ruling 2a on report 01c: \"A run that stops partway counts as a run.\")")
WRITTEN_BY_EVALUATE = ("evaluate writes a new feature's report itself, once, to its entry's results folder (the owner, 20 Dec 2026, his ruling 2a "
                       "on report 01c: \"to research/workstreams/ws_XX/results/ only\")")


def report_name(entry_id: str, universe: str) -> str:
    return f"{entry_id}_{universe}"


def results_folder(entry: dict) -> Path:
    """Where a new feature's record and report are written, relative to the working copy: research/workstreams/<the
    entry's registry file's name>/results (ws_06.yaml: research/workstreams/ws_06/results)."""
    return Path("research") / "workstreams" / Path(entry["file"]).stem / "results"


def _earlier_reports(entry_id: str, universe: str) -> dict:
    """{"count", "files"}: the runs an entry has had in an index, from its reports' and its records' names (see above).
    The count is the larger of the two: a report renamed _runN is run N; a record is the run its number says."""
    name = re.escape(report_name(entry_id, universe))
    pattern = re.compile(rf"{name}(?:_run(\d+))?\.json")
    recorded = re.compile(rf"{name}_record(\d+)\.json")
    root = Path(WORKING_COPY)
    folder = root / "research" / "workstreams"
    on_disk = [path for path in folder.rglob("*.json")] if folder.is_dir() else []
    here = [path for path in on_disk if pattern.fullmatch(path.name)]
    code, shown = registry._git(root, "log", "--all", "--reflog", "--format=", "--name-only", "--diff-filter=AR", "--", "research/workstreams")
    if code != 0:
        raise registry.NotRegistered(f"{entry_id}: git cannot be asked for the history of {folder}, so its earlier runs cannot be "
                                     "counted. Nothing is run.")
    names = {path.name for path in on_disk} | {Path(line.strip()).name for line in shown.splitlines() if line.strip()}
    found = [hit for hit in (pattern.fullmatch(name) for name in names) if hit]
    numbered = {hit.group(1) for hit in found if hit.group(1)}
    count = len(numbered) + any(path.name == f"{report_name(entry_id, universe)}.json" for path in here)
    if count == 0 and found:                     # a report added and since deleted
        count = 1
    records = [hit for hit in (recorded.fullmatch(name) for name in names) if hit]
    count = max([count] + [int(hit.group(1)) for hit in records])
    return {"count": count, "files": sorted({hit.group(0) for hit in found} | {hit.group(0) for hit in records})}


def _one_report_per_entry(entry_id: str, universe: str, config: Config, entry: dict | None = None) -> dict:
    """What the report says of its run's place among the entry's runs in this index, or NotRegistered where the entry has
    had as many runs as the lead's recorded word allows: one, and one more for each line of his word. With the entry,
    also where this run's record and report go (relative to the working copy), and NotRegistered where a report is
    already at the report's place."""
    earlier = _earlier_reports(entry_id, universe)
    count = max(earlier["count"], _RUNS.get((entry_id, universe), 0))
    lines = registry.runs_again(entry_id, universe, config.registry_folder)
    for line in lines:
        if not (Path(WORKING_COPY) / line["earlier_report"]).is_file():
            raise registry.NotRegistered(f"{entry_id}: the lead's word for a run again ({line['file']}, {line['block']}) names the earlier "
                                         f"report {line['earlier_report']}, which is not there. Rename it so and commit it first. Nothing is run.")
    if count > len(lines):
        where = ", ".join(earlier["files"]) or "made earlier in this process"
        raise registry.NotRegistered(f"{entry_id}: it has had {count} run(s) in the {universe} already ({where}), and the lead's recorded "
                                     f"word allows {len(lines)} run again(s). The owner, 14 Dec 2026, 4.5: one report per entry; a run again "
                                     "is on the lead's recorded word only, a runs_again_<date> line in a lead's registry file. The owner, 20 Dec "
                                     "2026, 2a: a run that stops partway counts as a run. Nothing is run.")
    got = {"name": report_name(entry_id, universe), "earlier_reports": count, "runs_again_recorded": lines, "this_run": count + 1}
    if entry is not None:
        folder = results_folder(entry)
        noise = f"{got['name']}_noise{got['this_run']}.json"
        for name in (f"{got['name']}.json", f"{got['name']}.md", noise):
            taken = Path(WORKING_COPY) / folder / name
            if taken.exists():
                raise registry.NotRegistered(f"{entry_id}: {(folder / taken.name).as_posix()} is already there, where this run's report goes. "
                                             "Rename the earlier report (_run1, _run2, ...) and commit it first. Nothing is run."
                                             if name != noise else f"{entry_id}: {(folder / name).as_posix()} is already there, where this run's "
                                             "noise t values go, and no run wrote it. Nothing is run.")
        got["report"] = (folder / f"{got['name']}.json").as_posix()
        got["record"] = (folder / f"{got['name']}_record{got['this_run']}.json").as_posix()
    return got


# ON A STAMP THE SESSION STOPS (the owner, 20 Dec 2026, his ruling 2h on report 01c): "On a stamp the session stops; the second
# index is not run until I rule." So a run is refused while the entry's report in the OTHER index is stamped and no
# clears_<date> line of a lead's file names it (research.lab.registry.clears). The report asked is the entry's latest there:
# the one under its own name, or the highest _runN where it has been renamed.
def _refuse_after_a_stamp(entry_id: str, universe: str, config: Config) -> None:
    """NotRegistered where the entry's report in the other index is stamped and the lead has not cleared it."""
    root = Path(WORKING_COPY)
    folder = root / "research" / "workstreams"
    for other in (index for index in registry.RUN_AGAIN_INDEXES if index != universe):
        pattern = re.compile(rf"{re.escape(report_name(entry_id, other))}(?:_run(\d+))?\.json")
        found = [(math.inf if hit.group(1) is None else int(hit.group(1)), path) for path in (folder.rglob("*.json") if folder.is_dir() else ())
                 if (hit := pattern.fullmatch(path.name))]
        if not found:
            continue
        latest = max(found)[1]
        relative = latest.relative_to(root).as_posix()
        try:
            stamped = json.loads(latest.read_text(encoding="utf-8")).get("may_be_recorded_as_tested") is False
        except (OSError, ValueError, AttributeError) as exc:
            raise registry.NotRegistered(f"{entry_id}: its report {relative} cannot be read ({type(exc).__name__}), so whether it is stamped "
                                         "is not known. Nothing is run.") from None
        if stamped and not registry.is_cleared(entry_id, other, relative, config.registry_folder):
            raise registry.NotRegistered(f"{entry_id}: its report {relative} is stamped \"{stats.ALARM_STAMP}\", and the lead has not cleared "
                                         f"it. On a stamp the session stops: the {universe} is not run until the owner rules (the owner, 20 Dec 2026, 2h), "
                                         "in a clears_<date> line of a lead's registry file that names that report. Nothing is run.")


def _record_the_run(runs: dict, entry: dict, universe: str, commit: str) -> None:
    """THE RUN'S RECORD, before any return is read (the owner, 20 Dec 2026, 2a): written through the results door, never
    over a file. NotRegistered, writing nothing, where a record is already at its place (another run of the entry in
    this index started first)."""
    from datetime import datetime, timezone

    record = {"what_it_is": RECORD_WHAT, "entry": entry["id"], "index": universe, "run": runs["this_run"], "commit": commit,
              "registered": entry, "report": runs["report"], "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        results.write_new(Path(WORKING_COPY) / runs["record"], record)
    except results.ResultExistsError:
        raise registry.NotRegistered(f"{entry['id']}: {runs['record']} is already there: another run of this entry in the {universe} "
                                     "started first. Nothing more is computed.") from None


# THE NOISE'S t VALUES (the owner, 24 Dec 2026: "Each run saves its noise features' t values, so that a noise bar can be computed
# again. Choose the smallest form that does it."). A new feature's run writes them to <ENTRY-ID>_<index>_noise<N>.json for its run N,
# just before its report, which names the file with a digest of the values (research.lab.noise_file: the form, and the bars made
# again). A run of the existing score has no results folder of its own and saves none.
SPLIT_ROWS = {f"group:{name}": f"by split: {name}" for name in JUDGED_SPLITS}


def _noise_kept(horizon: int, step: int, noise_ts: list | None, row_noise: dict | None, tier_b_ts: list | None) -> dict:
    """{the row, by its hold and its name: its noise features' t values} for one hold; {} where it has no noise bar. At the hold of
    one step the headline's are Tier B's, which start with the 5% bar's own."""
    if horizon > step:
        return {} if noise_ts is None else {f"{horizon}, the fixed offset": noise_ts}
    rows = {name: ts for name, ts in (row_noise or {}).items() if name != placebo.EVERY_MONTH}
    headline = tier_b_ts if tier_b_ts is not None else noise_ts
    return {**({} if headline is None else {f"{horizon}, {placebo.EVERY_MONTH}": headline}),
            **{f"{horizon}, {SPLIT_ROWS.get(name, name)}": ts for name, ts in rows.items()}}


def _save_the_noise(runs: dict, entry: dict, universe: str, config: Config, kept: dict) -> dict:
    """Writes the run's noise t values, never over a file, and gives what the report says of them."""
    saved = noise_file.content(entry["id"], universe, runs["this_run"], config.noise_seed, kept, first=config.noise_blocks * config.noise_block)
    file = Path(runs["report"]).parent / f"{runs['name']}_noise{runs['this_run']}.json"
    results.write_new(Path(WORKING_COPY) / file, saved)
    return {"file": file.as_posix(), "sha256_of_the_values": noise_file.digest(saved["t_in_ten_thousandths"])}


def _refused_names(config: Config) -> dict:
    """The names of the run's months the price door refused, with the reasons, from the loader's own record:
    {"names": {key: reason}, "no_price_file", "other_reasons", "stops_a_new_features_run"}; or {"names": None, "why"}
    where the run's loader keeps no record."""
    if config.refused_names is None:
        return {"names": None, "why": NO_RECORD_OF_REFUSED_NAMES}
    members = {key for month in config.months for key in config.panel.members.get(month.label, [])}
    names = {key: config.refused_names[key] for key in sorted(config.refused_names) if key in members}
    plain = sum(reason == NO_PRICE_FILE for reason in names.values())
    return {"names": names, "no_price_file": plain, "other_reasons": len(names) - plain, "stops_a_new_features_run": STOPS_A_NEW_FEATURES_RUN}


NO_MEMBERSHIP_TABLE = "the run's Config was built by hand, from no settings that name one"


def _membership_table(config: Config) -> dict:
    """The digest of the membership table the run is on (the owner, 20 Dec 2026, 2c): its file and SHA-256 as the run's
    settings read it, with the months and member months of the run."""
    named = getattr(config.settings, "membership_table", None)
    members = [config.panel.members.get(month.label, []) for month in config.months]
    out = {**(named or {"file": None, "sha256": None, "why": NO_MEMBERSHIP_TABLE}), "months": len(members)}
    return {**out, "member_months": sum(len(keys) for keys in members)}


def evaluate(feature: Feature, config: Config) -> dict:
    """One feature through every Section 6.2 metric. The report is a dict; `write` saves it."""
    universe = config.panel.universe
    costs = costs_for(universe)                 # an index with no registered cost is refused before anything else
    config, entry = _from_the_registry(feature, config)          # a new feature runs from its registry entry, or not at all
    runs = _one_report_per_entry(entry["id"], universe, config, entry) if entry else None    # one report per entry (4.5)
    if entry:
        _refuse_after_a_stamp(entry["id"], universe, config)                                 # the other index's stamp (20 Dec 2026, 2h)
    # A new feature runs from a clean working copy, and its report names the commit (the owner, 14 Dec 2026, 4.4): an
    # UncleanWorkingCopy error, naming what git shows, before anything is computed.
    copy = {"commit": working_copy.require_clean(WORKING_COPY), "clean": True} if config.purpose == NEW_FEATURE else None
    if config.tier_b:                         # a Tier B verdict that cannot be given is refused, not left out in silence
        if not (BOTH_BARS_ON and TIER_B_ON):
            raise ValueError("the run asks for a Tier B verdict, and Tier B's bar is not switched on: gate P1-G10 (its calibration "
                             "on fresh noise) has not passed")
        if config.noise_seed is None:
            raise ValueError("the run asks for a Tier B verdict and gives no noise seed: the noise bar at 0.5% cannot be made")
    if config.factor_days is not None and not (config.factor_source or {}).get("downloaded_utc"):
        raise ValueError("the run is given a table of known factors and no download date for it (Config.factor_source). Every report "
                         "states the download date, since the library revises past values. Nothing is run.")
    for month in config.months:                 # the locks first: nothing is computed for a run that holds a refused month
        locks.check_entry(month.entry, universe=universe, purpose=config.purpose, registry=config.registry, freeze=config.freeze)
    if config.purpose == NEW_FEATURE:            # every name through the door first: any reason but no price file stops the run (4.6)
        for key in sorted({key for month in config.months for key in config.panel.members.get(month.label, [])}):
            config.load_name(key)
        stopping = {key: reason for key, reason in _refused_names(config)["names"].items() if reason != NO_PRICE_FILE}
        if stopping:
            shown = "; ".join(f"{key}: {reason}" for key, reason in list(stopping.items())[:10])
            raise NamesRefused(f"{feature.label.id}: the price door refused {len(stopping)} name(s) of the run's months for a reason other "
                               f"than {NO_PRICE_FILE!r} (the owner, 14 Dec 2026, 4.6: {STOPS_A_NEW_FEATURES_RUN}): {shown}"
                               + (f"; and {len(stopping) - 10} more" if len(stopping) > 10 else "") + ". Nothing is run.")

    rows = []
    for month in config.months:
        view = config.panel.at(month.as_of)
        values = feature.values(view)
        if config.purpose == NEW_FEATURE:        # a value that is not a number, an infinite one or a repeated key (4.12)
            wrong = _refused_values(values)
            if wrong:
                raise ValuesRefused(f"{feature.label.id}: under {NEW_FEATURE!r} a value that is not a number, an infinite value or a "
                                    f"repeated key is refused (the owner, 14 Dec 2026, 4.12). In the month {month.label}: "
                                    + "; ".join(wrong[:10]) + (f"; and {len(wrong) - 10} more" if len(wrong) > 10 else "")
                                    + ". Nothing is reported.")
        controls = {name: control.values(view) for name, control in config.controls.items()}
        for key in view.keys():
            row = {"month": month.label, "date": month.entry, "universe": universe, "key": key,
                   "value": values.get(key), "sector": config.sectors.get((month.label, key)),
                   "market_cap": config.market_caps.get((month.label, key))}
            for name, found in controls.items():
                row[f"control:{name}"] = found.get(key)
            rows.append(row)
    table = pd.DataFrame(rows)
    table["value"] = pd.to_numeric(table["value"], errors="coerce")
    if runs:                                     # the run's record, before the first return is read (the owner, 20 Dec 2026, 2a)
        _refuse_too_few_values(feature.label.id, table, config)              # no run is used where no month can give an IC (22 Dec 2026)
        _record_the_run(runs, entry, universe, copy["commit"])
    control_columns = [f"control:{name}" for name in config.controls]
    month_of = {month.label: month for month in config.months}

    report = {"feature": {"id": feature.label.id, "workstream": feature.label.workstream, "inputs": list(feature.label.inputs),
                          "lag_rule": feature.label.lag_rule, "expected_sign": feature.label.expected_sign,
                          "literature_ref": feature.label.literature_ref},
              "universe": universe, "purpose": config.purpose,
              "months": {"first": config.months[0].label, "last": config.months[-1].label, "n": len(config.months)},
              "standard": "per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against "
                          "Student's t at those dates less one; Newey-West beside it for overlapping holds",
              "missing_values": "a name with no value is left out of every figure and counted under coverage; nothing is filled in",
              "run": config.run, "working_copy": copy, "by_horizon": {}}
    report["membership_table"] = _membership_table(config)
    report["the_labs_tables"] = _labs_tables(config)
    from_the_table = isinstance(config.controls, control_table.FromTheTable)
    report["controls"] = {"names": list(config.controls), "from_the_labs_control_table": from_the_table,
                          "table_sha256": config.controls.sha256 if from_the_table else None}
    if report["run"] is None:
        from research.lab import engine_pin

        report["run"] = engine_pin.stamp()

    primary = config.horizons[0]
    top_series: dict = {}
    judged_rows: list[str] = []
    tier_b_ts: list | None = None
    noise_kept: dict = {}                        # {row: its noise features' t values}, saved beside a new feature's report (24 Dec 2026)
    at_one_step = None                           # the headline's rows, for the price-only figure beside it (1.2)
    for horizon in config.horizons:
        placed = {label: calendar.place(month, horizon, config.trading_days, freeze=config.freeze) for label, month in month_of.items()}
        counted = [label for label, got in placed.items() if got["split"]]
        dropped: dict[str, int] = {}
        for got in placed.values():
            if not got["split"]:
                dropped[got["dropped"]] = dropped.get(got["dropped"], 0) + 1
        part = table[table["month"].isin(counted)].copy()
        if len(part):
            got = returns.for_members(part.rename(columns={"date": "entry"}), config.load_name, config.trading_days, horizon,
                                      purpose=config.purpose, registry=config.registry, freeze=config.freeze, no_return=config.no_return)
            part["ret"] = pd.to_numeric(pd.Series(list(got["return_pct"]), index=part.index), errors="coerce")
        else:
            part["ret"] = pd.Series(dtype="float64")
        ics = stats.ic_by_date(part, min_names=config.min_names)
        if horizon == config.step:
            at_one_step = part.copy()
        split_of = {month_of[label].entry: placed[label]["split"] for label in counted}
        row_noise = _row_noise(table, part, config, horizon, split_of, control_columns)
        noise_ts = row_noise[placebo.EVERY_MONTH] if row_noise is not None else _noise_ts(table, part, config, horizon)
        spy = {month_of[label].entry: _spy_return(config.spy_closes, month_of[label].entry, placed[label]["exit"]) for label in counted}
        top = stats.top_quintile(part, spy=spy, min_names=config.min_names)
        if horizon == primary:
            top_series = top.pop("over_universe_by_date")
            exits = {month_of[label].entry: placed[label]["exit"] for label in counted}
        else:
            top.pop("over_universe_by_date")
        # WHAT THE INCREMENTAL ROW IS MEASURED ON, beside the headline's (the owner, 12 Dec 2026, session 4: "Each report prints
        # the incremental row's coverage (names and months) beside the headline's"). A name that lacks any control is
        # left out of the row, so it has fewer names than the headline, and fewer months where no name has them all.
        incremental = {"controls": list(config.controls), "ic": None, "measured_on": None,
                       "the_headline_is_measured_on": _measured_on(part, ics), "left_out": INCREMENTAL_LEFT_OUT}
        if control_columns:
            beyond = stats.residual(part, controls=control_columns)
            beyond_ics = stats.ic_by_date(beyond, min_names=config.min_names)
            incremental["ic"] = _summary(beyond_ics, config, horizon)
            incremental["measured_on"] = _measured_on(beyond, beyond_ics)
        by_sector = {sector: _summary(found, config, horizon) for sector, found in stats.ic_by_sector(part, min_names=config.min_names).items()}
        for sector, found in by_sector.items():  # a blank row says why (project decision, 23 Dec 2026)
            if not found["n_dates"]:
                found["why_blank"] = _why_blank(part[part["sector"] == sector], config.min_names)
        sector_neutral, out_sector = stats.neutral(part, by="sector")
        sized = part.assign(size_group=stats.size_groups(part))
        size_neutral, out_size = stats.neutral(sized, by="size_group")
        report["by_horizon"][horizon] = {
            "months": {"counted": len(counted), "dropped": dropped},
            "names_with_a_value_and_a_return": int((part["value"].notna() & part["ret"].notna()).sum()),
            "ic": _summary(ics, config, horizon, noise_ts, headline=True),
            "quintiles": stats.quintiles(part, min_names=config.min_names),
            "top_quintile": top,
            "ties": stats.ties_at_the_edges(part, min_names=config.min_names),       # equal values at the edge of a fifth (the owner, 23 Dec 2026)
            "incremental": incremental,
            "by_split": stats.by_group(ics, split_of, step=config.step, horizon=horizon),
            "by_three_year_block": stats.by_group(ics, stats.three_year_blocks(list(ics)), step=config.step, horizon=horizon),
            "by_market_direction": stats.by_group(ics, stats.market_direction(part), step=config.step, horizon=horizon),
            "by_sector": by_sector,
            "sector_neutral": {"ic": _summary(stats.ic_by_date(sector_neutral, min_names=config.min_names), config, horizon),
                               "names_left_out": out_sector},
            "size_neutral": {"ic": _summary(stats.ic_by_date(size_neutral, min_names=config.min_names), config, horizon),
                             "names_left_out": out_size},
        }
        made = _tier_b(report["by_horizon"][horizon]["ic"], table, part, config, horizon)
        if horizon == config.step:
            tier_b_ts = made
        noise_kept.update(_noise_kept(horizon, config.step, noise_ts, row_noise, made))
        if row_noise is not None:               # the rows Section 6.4 judges by their sign, each with its own noise bar beside it
            here = report["by_horizon"][horizon]
            predicted = feature.label.expected_sign
            for name in JUDGED_SPLITS:
                if f"group:{name}" in row_noise and name in here["by_split"]:
                    _by_its_sign(here["by_split"][name], row_noise[f"group:{name}"], config, asks=THE_PREDICTED_SIGN, predicted_sign=predicted)
                    judged_rows.append(f"by split: {name}")
            if placebo.INCREMENTAL in row_noise and here["incremental"]["ic"] is not None:
                _by_its_sign(here["incremental"]["ic"], row_noise[placebo.INCREMENTAL], config, asks=IN_THE_PREDICTED_DIRECTION,
                             predicted_sign=predicted)
                judged_rows.append("incremental")
        if not calibrated(horizon, config.step):
            _no_verdict(report["by_horizon"][horizon])
        elif BOTH_BARS_ON:
            _no_noise_bar(report["by_horizon"][horizon])

    report["price_only_headline"] = _price_only_headline(at_one_step, config)       # beside the headline: a figure, no verdict (1.2)
    not_calibrated = [horizon for horizon in config.horizons if not calibrated(horizon, config.step)]
    report["calibration"] = {"not_calibrated_holds": not_calibrated, "why": NOT_CALIBRATED_WHY if not_calibrated else None,
                             "dates_whose_holds_do_not_overlap": NON_OVERLAPPING_WHY if not_calibrated else None,
                             "the_fixed_offsets_verdict_is_switched_on": (NON_OVERLAPPING_VERDICT_ON or BOTH_BARS_ON) if not_calibrated else None,
                             "both_bars": {"on": BOTH_BARS_ON, "why": BOTH_BARS_WHY if BOTH_BARS_ON else None,
                                           "seed": config.noise_seed if BOTH_BARS_ON else None,
                                           "noise_features": config.noise_blocks * config.noise_block
                                           if BOTH_BARS_ON and config.noise_seed is not None else None,
                                           "holds_that_get_a_verdict": [horizon for horizon in config.horizons
                                                                        if placebo.gets_a_verdict(config.step, horizon)],
                                           "rows_with_a_noise_bar": judged_rows,
                                           "rows_judged_by_their_sign": list(judged_rows),
                                           "rows_why": ROW_BARS_WHY if judged_rows else None,
                                           "noise_path": NOISE_PATH if BOTH_BARS_ON else None},
                             "tier_b": {"asked": bool(config.tier_b), "on": TIER_B_ON, "alpha": TIER_B_ALPHA,
                                        "noise_features": config.tier_b_blocks * config.noise_block if config.tier_b else None,
                                        "why": TIER_B_WHY if config.tier_b else None}}
    report["ic_decay"] = {horizon: report["by_horizon"][horizon]["ic"]["mean"] for horizon in config.horizons}
    report["turnover"] = stats.turnover(table, step=config.step, cost_bps_per_side=costs[0], min_names=config.min_names)
    report["turnover"]["ties"] = stats.ties_at_the_edges(table, with_a_return=False, min_names=config.min_names)
    report["turnover"]["beside"] = [
        {"cost_bps_per_side": other, "cost_drag_pct_a_year": stats.cost_drag(report["turnover"]["mean"], other, step=config.step)}
        for other in costs[1:]]
    report["coverage"] = stats.coverage(table)
    # "A feature whose data starts late still runs on every month; months with too few names drop out and its coverage
    # says so" (the owner, 14 Dec 2026, 6.2).
    with_a_value = table.groupby("month", sort=True)["value"].count()
    report["coverage"]["too_few_names"] = {"min_names": config.min_names,
                                           "months": [label for label in sorted(month_of) if with_a_value.get(label, 0) < config.min_names]}
    report["names_the_door_refused"] = _refused_names(config)          # every report (the owner, 14 Dec 2026, 4.6)
    factors = None
    if config.factor_days is not None:
        held = {entry: exit_day for entry, exit_day in exits.items() if exit_day is not None}
        lacking = sorted(day for entry, exit_day in held.items() for day in config.trading_days
                         if entry < day <= exit_day and day not in config.factor_days)
        if lacking:                              # `compounded` multiplies the days it is given: a missing day would make a shorter hold
            raise ValueError(f"the table of known factors has no row for {len(set(lacking))} trading day(s) inside the run's holds, the first "
                             f"{lacking[0].isoformat()}. A hold's factor return is not made from fewer days than the hold has.")
        factors = {entry: compounded(config.factor_days, entry, exit_day) for entry, exit_day in held.items()}
    report["factor_exposure"] = stats.factor_exposure(top_series, factors)
    if report["factor_exposure"].get("computed"):
        report["factor_exposure"]["of"] = (f"the top quintile's return less the equal-weighted universe's, {primary} trading days")
    if config.factor_days is not None:
        report["factor_exposure"]["source"] = config.factor_source
    report["alarm"] = stats.alarm(report["ic_decay"])
    report["stamp"] = stats.ALARM_STAMP if report["alarm"]["tripped"] else None
    report["may_be_recorded_as_tested"] = not report["alarm"]["tripped"]
    report["registered"] = entry
    report["verdict_at_the_registered_tier"] = _verdict_at_the_registered_tier(report, entry, config) if entry else None
    report["the_sp400s_clause"] = _sp400s_clause(report, entry, config) if entry else None
    report["no_headline_t"] = _no_headline_t(report["by_horizon"][config.step]["ic"], config) if entry else None
    report["fdr_input"] = _fdr_input(report, entry, config, tier_b_ts) if entry else None
    report["one_report_per_entry"] = runs
    if runs:                                     # the run is made: this process counts it (4.5)
        _RUNS[(entry["id"], universe)] = runs["this_run"]
        report["noise_t_values"] = _save_the_noise(runs, entry, universe, config, noise_kept)
        # The report, written by the run itself to its one place (the owner, 20 Dec 2026, 2a).
        _save(report, Path(WORKING_COPY) / results_folder(entry), runs["name"])
    return report


def _n(value, places: int = 4, signed: bool = False) -> str:
    if value is None or (isinstance(value, float) and value != value):
        return "-"
    return f"{value:+.{places}f}" if signed else f"{value:.{places}f}"


def _sentence(text: str) -> str:
    """A sentence started with a capital and otherwise left as it is written. (Python's own `capitalize` lower-cases
    the rest: "the headline rank IC ... in the S&P 500" came out "The headline rank ic ... in the s&p 500" in the
    two reports of the known-null run of 12 Dec 2026.)"""
    return text[:1].upper() + text[1:]


def _sign_text(sign: dict) -> str:
    """A sign row's reading in words: "the predicted sign: yes", "in the predicted direction: no", or "no predicted
    sign" (a feature that predicts none; "-" where the row has no mean)."""
    if sign["holds"] is None:
        return "no predicted sign" if sign["predicted_sign"] is None else f"{sign['asks']}: -"
    return f"{sign['asks']}: {'yes' if sign['holds'] else 'no'}"


def _ic_row(name: str, got: dict, *, noise_column: bool = False, no_verdict: bool = False) -> str:
    """One row of an IC table. At a hold that is not calibrated the platform's t, the Newey-West t and the bar
    they were held to are left out, and there is no verdict: they stay in the result file.

    noise_column   the headline's table (_HEADLINE_HEAD): the noise bar beside the Student's bar, so that its verdict,
                   which is by both bars, can be read as both (the owner, 14 Dec 2026, session C3, item 8); "-" for a row
                   with no noise bar
    no_verdict     the S&P 400's headline table: no verdict in the last column (his item 8: "the S&P 400's 21-day cell
                   gives no verdict"). The result file is not changed."""
    if got.get("calibration") == NOT_CALIBRATED:
        t, newey_west, bar, noise, verdict = LEFT_OUT, LEFT_OUT, LEFT_OUT, LEFT_OUT, NO_VERDICT
    else:
        t, newey_west, bar = _n(got["t"], 2), _n(got["t_newey_west"], 2), _n(got["t_bar"], 2)
        noise = _n(got["both_bars"]["noise_bar"], 2) if isinstance(got.get("both_bars"), dict) else "-"
        if no_verdict:
            verdict = NO_VERDICT
        elif got.get("verdict") == JUDGED_BY_ITS_SIGN:
            verdict = _sign_text(got["sign"])
        else:
            verdict = NO_NOISE_BAR if got.get("verdict") == NO_NOISE_BAR else "yes" if got["significant"] else "no"
    noise_cell = f" {noise} |" if noise_column else ""
    return (f"| {name} | {_n(got['mean'], signed=True)} | {t} | {newey_west} | {got['n_dates']} | "
            f"{_n(got['n_dates_eff'], 1)} | {bar} |{noise_cell} {_n(got['share_positive'], 2)} | {_n(got['ic_ir_annual'], 2)} | "
            f"{verdict} |")


_IC_HEAD = ("| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |\n"
            "|---|---|---|---|---|---|---|---|---|---|")
# The headline's table, "1 and 2. Mean rank IC" (the owner, 14 Dec 2026, session C3, item 8): the noise bar beside the
# Student's bar, so that "yes" can be read as both bars.
_HEADLINE_HEAD = ("| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year "
                  "| Clears the bar |\n|---|---|---|---|---|---|---|---|---|---|---|")
SP400_HEADLINE_NO_VERDICT = ("In the S&P 400's report this table gives no verdict at {step} trading days: the verdict at the registered tier is the "
                             "S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above")
# WS-06's place 9 (project decision, 23 Dec 2026; built 24 Dec 2026): the longer holds are judged in either index, and the S&P 400's
# first table says so. Until then it read as if nothing in that report were.
SP400_VERDICT_BELOW = "a verdict, below"
SP400_LONGER_HOLDS = ("{holds} trading days have a verdict, by both bars on the fixed offset: it is in the table \"Both bars\", below, and is not "
                      "part of a tier's rule")


def _longer_holds_judged(report: dict) -> list:
    """The holds longer than the step that this report gives a verdict at: those whose fixed offset is held to both bars."""
    return [hold for hold, got in report["by_horizon"].items() if (got["ic"].get("non_overlapping") or {}).get("both_bars")]


def _apart_lines(report: dict, holds: list) -> list[str]:
    """The remedy's table: for each long hold, the mean IC of every offset of dates whose holds do not overlap.
    Only the fixed offset has a bar and a verdict, and only at a hold where a t is given."""
    blocks = {hold: report["by_horizon"][hold]["ic"].get("non_overlapping") for hold in holds}
    blocks = {hold: block for hold, block in blocks.items() if block}
    if not blocks:
        return []
    first = next(iter(blocks.values()))["first_month"]
    lines = ["", "### Dates whose holds do not overlap", "",
             f"{_sentence(NON_OVERLAPPING_WHY)}. The fixed offset is 0: the window's first month, {first}. Such dates are not quite "
             "apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.", "",
             "| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |",
             "|---|---|---|---|---|---|---|---|"]
    for hold, block in blocks.items():
        for one in block["by_offset"]:
            fixed = one["offset"] == block["fixed_offset"]
            if not block["t_given"]:
                verdict = "figures only"
            elif not fixed:
                verdict = "no verdict"
            elif block.get("verdict") == NO_NOISE_BAR:
                verdict = NO_NOISE_BAR
            elif one["significant"] is None:
                verdict = NOT_CALIBRATED
            else:
                verdict = "yes" if one["significant"] else "no"
            lines.append(f"| {hold} | {one['offset']}{' (fixed)' if fixed else ''} | {one['first_month_with_a_value'] or '-'} | {one['n_dates']} | "
                         f"{_n(one['mean'], signed=True)} | {_n(one['t'], 2)} | {_n(one['t_bar'], 2)} | {verdict} |")
    return lines


def _pct(share) -> str:
    return "-" if share is None else f"{100 * share:.2f}%"


def _both_bars_lines(report: dict) -> list[str]:
    """Both bars, for the headline rank IC at each hold that gets a verdict: the t, the Student's bar, the noise
    bar with its interval, the share of the noise beyond the t and beyond the Student's bar, and the verdict.
    Nothing where both bars are switched off."""
    told = (report.get("calibration") or {}).get("both_bars") or {}
    if not told.get("on"):
        return []
    lines = ["", "### Both bars", "",
             f"{_sentence(BOTH_BARS_WHY)}. The noise seed is {told['seed'] if told['seed'] is not None else 'not given'}. Every other row of "
             "this report keeps its t and its Student's bar and has no verdict: it has no noise bar.", "",
             "| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |",
             "|---|---|---|---|---|---|---|---|---|"]
    for hold in told["holds_that_get_a_verdict"]:
        ic = report["by_horizon"][hold]["ic"]
        apart = ic.get("non_overlapping")
        both = (apart or ic).get("both_bars")
        on = "every month" if apart is None else f"the fixed offset ({apart['by_offset'][apart['fixed_offset']]['n_dates']} dates)"
        if both is None:
            lines.append(f"| {hold} | {on} | - | - | - | - | - | - | {NO_NOISE_BAR} |")
            continue
        lines.append(_both_bars_row(hold, on, both))
        if apart is None:                        # the rows Section 6.4 judges, at the hold of one step
            part = report["by_horizon"][hold]
            for row in told.get("rows_with_a_noise_bar") or []:
                found = part["incremental"]["ic"] if row == "incremental" else part["by_split"].get(row.split(": ", 1)[1])
                if found and found.get("bars_beside"):                    # a row judged by its sign: its bars are figures beside it
                    lines.append(_both_bars_row(hold, row, found["bars_beside"], verdict=NO_VERDICT_FROM_THE_BARS))
                elif found and found.get("both_bars"):
                    lines.append(_both_bars_row(hold, row, found["both_bars"]))
    saved = report.get("noise_t_values")
    if saved:
        lines += ["", f"The noise features' t values are in {saved['file']}: every noise bar here can be made from them again."]
    if told.get("rows_with_a_noise_bar"):
        lines += ["", f"{_sentence(ROW_BARS_WHY)}. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and "
                      "what its sign reads are in its own table, and what promotion asks of it is that section's."]
    tier_b = {hold: report["by_horizon"][hold]["ic"]["tier_b"] for hold in report["by_horizon"] if report["by_horizon"][hold]["ic"].get("tier_b")}
    if tier_b:
        lines += ["", "### Tier B: both bars at 0.5%", "", f"{TIER_B_WHY}. The 5% verdict above is not changed by it.", "",
                  "| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | "
                  "Noise beyond the Student's bar | Noise features | Clears both at 0.5% |",
                  "|---|---|---|---|---|---|---|---|---|"]
        lines += [_both_bars_row(hold, "every month", both) for hold, both in tier_b.items()]
    return lines


def _both_bars_row(hold, on: str, both: dict, verdict: str | None = None) -> str:
    low, high = both["noise_bar_interval"] or (None, None)
    return (f"| {hold} | {on} | {_n(both['t'], 2)} | {_n(both['students_bar'], 2)} | {_n(both['noise_bar'], 2)} ({_n(low, 2)} to "
            f"{_n(high, 2)}) | {_pct(both['share_of_noise_beyond_the_t'])} | {_pct(both['share_of_noise_beyond_the_students_bar'])} | "
            f"{both['noise_features_with_a_t']} | {verdict if verdict is not None else 'yes' if both['clears_both'] else 'no'} |")


def _registered_lines(report: dict) -> list[str]:
    """For a run made from a registry entry: the entry, the verdict at the registered tier and the FDR step's input,
    before the figures. Nothing for a run of the existing score."""
    entry, verdict, fdr = report.get("registered"), report.get("verdict_at_the_registered_tier"), report.get("fdr_input")
    clause = report.get("the_sp400s_clause")
    if not entry or not (verdict or clause):
        return []
    registered = (f"Registry entry {entry['id']} ({entry['file']}, at commit {entry['commit'][:7]}): tier {entry['tier']}, predicted sign "
                  f"{entry['predicted_sign']:+d}, noise seed {entry['noise_seed']}."
                  + (" It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the "
                     "count of tests." if entry["harness_check"] else ""))
    if verdict:
        level = f"{100 * verdict['level']:g}%"
        lines = ["## Registered, and the verdict at the registered tier", "", registered, "",
                 f"**The verdict at the registered tier (Tier {verdict['tier']}, both bars at {level}): {verdict['reads'].upper()}.** "
                 f"{_sentence(verdict['judged'])} at {level}: t {_n(verdict['t'], 2)}; Student's bar {_n(verdict['students_bar'], 2)}; noise bar "
                 f"{_n(verdict['noise_bar'], 2)}, from {verdict['noise_features_with_a_t']} sticky noise features.",
                 "", f"{_sentence(verdict['in_this_index']['section_6_4'])}. Promotion is that section's: this verdict is one of the things it asks."]
    else:                                        # the S&P 400's report: its clause, and no verdict at the tier
        # The words the registry's check holds the entry's result to (the owner, 22 Dec 2026): "no figure" where there is no mean.
        reads = " ".join(f"{_sentence(asked)}: {answer.upper()}." for asked, answer in registry.clause_words(clause))
        lines = ["## Registered, and the S&P 400's clause", "", registered, "",
                 f"**{_sentence(clause['label'])} (PROGRAM.md Section 6.4). {reads}** The headline mean rank IC at {clause['hold']} trading days "
                 f"in this index is {_n(clause['mean'], signed=True)}; the feature's predicted sign is {clause['predicted_sign']:+d}. "
                 f"{_sentence(clause['section_6_4'])}.",
                 "", "The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. "
                     "Promotion is that section's."]
    if report.get("no_headline_t"):
        lines += ["", f"The headline has no t: {report['no_headline_t']}."]
    if fdr and fdr.get("p") is not None:
        made = (f"p = {_n(fdr['p'])}. {_sentence(fdr['why'])}." if fdr.get("why") else
                f"p = {_n(fdr['p'])}, the larger of the Student's p "
                f"({_n(fdr['students_p'])}) and the share of the {fdr['noise_features_with_a_t']} noise features at or beyond its |t| "
                f"({_n(fdr['share_of_noise_at_or_beyond_the_t'])}).")
        lines += ["", f"The FDR step's input (no verdict is taken from it): {made} PROGRAM.md Section 6.4."
                      + (" This entry is a harness check: it is outside the FDR family, and its p goes to no FDR step."
                         if fdr["outside_the_family"] else "")]
    elif fdr:
        lines += ["", f"The FDR step's input is not given here: {fdr['why']}."]
    return lines + [""]


def _price_only_lines(got: dict | None) -> list[str]:
    """The price-only figure beside the headline's table (the owner, 14 Dec 2026, 1.2): a figure, no verdict."""
    if not got:
        return []
    if not got["computed"]:
        return ["", f"Price-only, beside the total-return headline: not computed: {got['why']}."]
    line = (f"Price-only, beside the total-return headline (a figure, no verdict): mean rank IC {_n(got['mean'], signed=True)} at "
            f"{got['hold']} trading days, t {_n(got['t'], 2)}, {got['n_dates']} dates.")
    refused = got.get("names_the_door_refused")
    if refused:
        line += (f" The price-only door refused {len(refused)} name(s): "
                 + "; ".join(f"{key}: {reason}" for key, reason in list(refused.items())[:20])
                 + (f"; and {len(refused) - 20} more, in the result file." if len(refused) > 20 else "."))
    return ["", line, f"{_sentence(got['what'])}."]


def _run_line(report: dict) -> list[str]:
    """Where the run was made from: the commit of a clean working copy (a new feature's run, the owner's ruling 4.4) and the
    engine's stamp (research.lab.engine_pin.stamp). Nothing for a stamp handed in that is not one."""
    copy, run = report.get("working_copy"), report.get("run") or {}
    parts = []
    if copy:
        parts.append(f"Run from commit {copy['commit']}, the working copy clean (checked before the run)")
    if isinstance(run, dict) and run.get("engine_tree"):
        yes = {True: "yes", False: "no"}
        parts.append(f"engine tree {run['engine_tree'][:12]}, on the pinned engine: {yes.get(run.get('on_pinned_engine'), '-')}; "
                     f"uncommitted changes in the engine: {yes.get(run.get('engine_uncommitted_changes'), '-')}, in the lab's code: "
                     f"{yes.get(run.get('lab_uncommitted_changes'), '-')}")
    return [_sentence("; ".join(parts)) + "."] if parts else []


def _membership_line(report: dict) -> list[str]:
    """The digest of the membership table the run is on (the owner, 20 Dec 2026, 2c). Nothing for a report made before it."""
    got = report.get("membership_table")
    if not got:
        return []
    said = f"{got['file']}, SHA-256 {got['sha256']}" if got["sha256"] else f"not known: {got['why']}"
    return [f"Membership table: {said}; the run is on {got['member_months']} member months in {got['months']} months."]


def _ties_lines(report: dict) -> list[str]:
    """In how many months equal values cross the edge of a fifth, at each hold (the owner, 23 Dec 2026: "Ties: change no figure.
    The report says in how many months equal values cross the edge of a fifth."). Nothing for a report made before it."""
    held = {horizon: got["ties"] for horizon, got in report["by_horizon"].items() if got.get("ties")}
    if not held:
        return []
    said = "; ".join(f"at {horizon} trading days {ties['any_edge']} of {ties['n_dates']} (the top fifth's edge: {ties['top_edge']})"
                     for horizon, ties in held.items())
    why = (" In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: "
           "read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched."
           if any(ties["any_edge"] for ties in held.values()) else "")
    return ["", f"Months in which equal values cross the edge of a fifth: {said}.{why}"]


def markdown(report: dict) -> str:
    """The report as Markdown: for a run made from a registry entry, the entry and the verdict at the registered tier;
    then one section a metric, in Section 6.2's order."""
    label = report["feature"]
    lines = [f"# {label['id']} on {report['universe']}", ""]
    if report.get("stamp"):
        lines += [f"**{report['stamp'].upper()}** ({report['stamp']}). The mean rank IC is {stats.ALARM_AT:.2f} or more at "
                  f"{', '.join(str(h) for h in report['alarm']['at'])} trading days. It cannot be recorded as tested until the lead clears it.", ""]
    lines += [f"Workstream {label['workstream']}. Inputs: {', '.join(label['inputs'])}. Lag rule: {label['lag_rule']}. "
              f"Expected sign: {label['expected_sign']}. Reference: {label['literature_ref'] or 'none'}.",
              f"Months {report['months']['first']} to {report['months']['last']} ({report['months']['n']}). Purpose: {report['purpose']}.",
              f"The standard: {report['standard']}. {_sentence(report['missing_values'])}."]
    lines += _run_line(report) + _membership_line(report)
    lines += [f"The lab's table {table['name']} was handed to the feature: {table['file']}, SHA-256 {table['sha256']}. A known limit: "
              f"{table['limit']}." for table in report.get("the_labs_tables") or []] + [""]
    lines += _registered_lines(report)
    runs = report.get("one_report_per_entry")
    if runs:                                     # one report per entry; a run again on the lead's recorded word (4.5)
        said = f"Run {runs['this_run']} of {label['id']} in the {report['universe']}"
        if runs["this_run"] > 1:
            word = runs["runs_again_recorded"][runs["this_run"] - 2]
            said += f", on the lead's recorded word ({word['file']}, {word['block']}): \"{word['his_words']}\""
        lines += [said + ".", ""]
    sp400s = report.get("the_sp400s_clause") is not None       # a registry run in the S&P 400: no verdict at the tier
    lines += ["## 1 and 2. Mean rank IC", "", _HEADLINE_HEAD]
    judged = _longer_holds_judged(report) if sp400s else []
    for horizon, got in report["by_horizon"].items():
        row = _ic_row(f"{horizon} trading days", got["ic"], noise_column=True, no_verdict=sp400s)
        lines.append(row.removesuffix(f" {NO_VERDICT} |") + f" {SP400_VERDICT_BELOW} |" if horizon in judged else row)
    if sp400s:
        lines += ["", f"{SP400_HEADLINE_NO_VERDICT.format(step=report['the_sp400s_clause']['hold'])}."
                      + (f" {SP400_LONGER_HOLDS.format(holds=' and '.join(map(str, judged)))}." if judged else "")]
    lines += _price_only_lines(report.get("price_only_headline"))
    held_back =(report.get("calibration") or {}).get("not_calibrated_holds") or []
    if held_back:
        lines += ["", f"**At {', '.join(str(h) for h in held_back)} trading days the platform's t and the Newey-West t are left out of "
                      f"this report**: {LEFT_OUT_WHY}. This holds for every figure at those holds below. What is judged at such a hold "
                      "is in the table of dates whose holds do not overlap, below."]
    lines += _both_bars_lines(report)
    if held_back:
        lines += _apart_lines(report, held_back)
    lines += ["", "Months that count at each holding period (the boundary rule): " + "; ".join(
        f"{horizon}: {got['months']['counted']}" + (f" (dropped: {got['months']['dropped']})" if got["months"]["dropped"] else "")
        for horizon, got in report["by_horizon"].items()), ""]
    lines += ["## 3. Quintile forward excess returns", "", "| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |", "|---|---|---|---|---|---|---|---|"]
    for horizon, got in report["by_horizon"].items():
        q = got["quintiles"]
        groups = q["excess_by_group"] or [None] * 5
        order = "-" if q["rises_group_by_group"] is None else "rising" if q["rises_group_by_group"] else "falling" if q["falls_group_by_group"] else "no"
        lines.append(f"| {horizon} | " + " | ".join(_n(g, 2, True) for g in groups) + f" | {_n(q['top_minus_bottom'], 2, True)} | {order} |")
    lines += _ties_lines(report)
    lines += ["", "## 4. Long-only top quintile", "", "| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |", "|---|---|---|---|---|"]
    for horizon, got in report["by_horizon"].items():
        top = got["top_quintile"]
        lines.append(f"| {horizon} | {_n(top['over_universe'], 2, True)} | {_n(top['over_spy'], 2, True)} | {top['n_dates']} | {top['dates_with_spy']} |")
    lines += ["", "## 5. IC decay", "", "| Holding period | Mean IC |", "|---|---|"]
    lines += [f"| {horizon} | {_n(mean, signed=True)} |" for horizon, mean in report["ic_decay"].items()]
    turn = report["turnover"]
    lines += ["", "## 6. Turnover of the top quintile", "",
              f"Mean share replaced a month: {_n(turn['mean'], 3)}. Cost drag at {turn['cost_bps_per_side']:g} basis points a side: "
              f"{_n(turn['cost_drag_pct_a_year'], 2)}% a year"
              + "".join(f" (at {other['cost_bps_per_side']:g} basis points a side: {_n(other['cost_drag_pct_a_year'], 2)}% a year)"
                        for other in turn.get("beside", [])) + ".", ""]
    if turn.get("ties"):
        lines += [f"Months in which equal values cross the edge of the top fifth: {turn['ties']['top_edge']} of {turn['ties']['n_dates']}.", ""]
    lines += ["## 7. Incremental value", ""]
    for horizon, got in report["by_horizon"].items():
        inc = got["incremental"]
        if inc["ic"] is None:
            lines.append(f"{horizon} trading days: no controls were given.")
        elif inc["ic"].get("calibration") == NOT_CALIBRATED:
            lines.append(f"{horizon} trading days, beyond {', '.join(inc['controls'])}: mean IC {_n(inc['ic']['mean'], signed=True)} "
                         f"({inc['ic']['n_dates']} dates; the platform's t and the Newey-West t are {LEFT_OUT}: they are in the result file).")
        else:
            beside, sign = inc["ic"].get("bars_beside"), inc["ic"].get("sign")
            judged = ""
            if beside and sign:                      # judged by its sign (PROGRAM.md Section 6.4: "has positive incremental IC")
                predicted = {1: "positive", -1: "negative"}.get(sign["predicted_sign"], "none")
                reads = ("no predicted sign" if sign["predicted_sign"] is None
                         else "-" if sign["holds"] is None else "yes" if sign["holds"] else "no")
                judged = (f" In the predicted direction: {reads} (the feature's predicted sign: {predicted}). Its own noise bar, "
                          f"{_n(beside['noise_bar'], 2)}, is shown beside it: no verdict is taken from it.")
            lines.append(f"{horizon} trading days, beyond {', '.join(inc['controls'])}: mean IC {_n(inc['ic']['mean'], signed=True)} "
                         f"(t {_n(inc['ic']['t'], 2)}, Newey-West t {_n(inc['ic']['t_newey_west'], 2)}, bar {_n(inc['ic']['t_bar'], 2)}, "
                         f"{inc['ic']['n_dates']} dates).{judged}")
        if inc["ic"] is not None and inc.get("measured_on"):       # its months and names, beside the headline's (the owner, 12 Dec 2026, session 4)
            lines.append(f"Measured on {_measured_on_words(inc['measured_on'])}; the headline on "
                         f"{_measured_on_words(inc['the_headline_is_measured_on'])}. {_sentence(inc['left_out'])}.")
    lines += ["", "## 8. Stability", ""]
    for horizon, got in report["by_horizon"].items():
        lines += [f"### {horizon} trading days", "", _IC_HEAD]
        for title, part in (("split", "by_split"), ("block", "by_three_year_block"), ("market", "by_market_direction"), ("sector", "by_sector")):
            lines += [_ic_row(f"{title}: {name}", found) for name, found in got[part].items()]
        lines += [_ic_row("sector-neutral", got["sector_neutral"]["ic"]), _ic_row("size-neutral", got["size_neutral"]["ic"]),
                  *_blank_lines(got), "", f"Names left out of the sector-neutral figure: {got['sector_neutral']['names_left_out']}; of the size-neutral: "
                      f"{got['size_neutral']['names_left_out']}.", ""]
    cover = report["coverage"]
    lines += ["## 9. Coverage", "", f"All: {cover['all']['with_a_value']} of {cover['all']['names']} name-months have a value ({cover['all']['pct']}%).", ""]
    if cover.get("by_sector"):
        lines += ["| Sector | Names | With a value | % |", "|---|---|---|---|"]
        lines += [f"| {sector} | {got['names']} | {got['with_a_value']} | {got['pct']} |" for sector, got in cover["by_sector"].items()]
        lines.append("")
    lowest = sorted(cover["by_date"].items(), key=lambda item: (item[1]["pct"] if item[1]["pct"] is not None else 0))[:3]
    lines += ["Lowest months: " + "; ".join(f"{day}: {got['pct']}%" for day, got in lowest) + ".", ""]
    few = cover.get("too_few_names")
    if few:
        lines += [f"Months in which fewer than {few['min_names']} names have a value, so that they drop out of every figure that needs "
                  f"{few['min_names']}: {len(few['months'])}" + (f" ({', '.join(few['months'])})." if few["months"] else "."), ""]
    door = report.get("names_the_door_refused")
    if door and door["names"] is None:
        lines += [f"Names the price door refused: not known: {door['why']}.", ""]
    elif door:
        lines += [f"Names the price door refused: {len(door['names'])} (no price file: {door['no_price_file']}; any other reason: "
                  f"{door['other_reasons']})." + "".join(f" {key}: {reason}." for key, reason in list(door["names"].items())[:20])
                  + (f" And {len(door['names']) - 20} more, in the result file." if len(door["names"]) > 20 else ""), ""]
    exposure = report["factor_exposure"]
    lines += ["## 10. Known factors", ""]
    if exposure.get("computed"):
        lines += [f"Of {exposure.get('of', 'the series')}: alpha {_n(exposure['alpha'], 3, True)}% a hold; " + "; ".join(
            f"{name} {_n(beta, 3, True)}" for name, beta in exposure["betas"].items()) + f". R squared {_n(exposure['r_squared'], 3)}, "
                  f"{exposure['n_dates']} dates.", ""]
    else:
        lines += [f"Not computed: {exposure.get('why')}.", ""]
    source = exposure.get("source")
    if source:                                   # every report states the download date (the owner, 12 Dec 2026): the library revises past values
        vintage = f", made from the CRSP database of {source['crsp_vintage']}" if source.get("crsp_vintage") else ""
        lines += [f"The factors are {source.get('library', 'the factor library')}'s daily files, downloaded "
                  f"{source.get('downloaded_nz') or source['downloaded_utc']} ({source['downloaded_utc']}){vintage}. "
                  f"A known limit: {source.get('known_limit', 'the library revises past values')}.", ""]
    return "\n".join(lines)


def _plain(value):
    """A report with every key and date as text, so that it can be written as JSON."""
    if isinstance(value, dict):
        return {str(key): _plain(found) for key, found in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(found) for found in value]
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, (date, Path)):
        return str(value)
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        return value.item()
    return value


def write(report: dict, folder, name: str | None = None) -> tuple[Path, Path]:
    """Save the report as <folder>/<name>.json and <name>.md. Neither is written over an earlier one. A new feature's
    report is refused, whatever its folder or name: `evaluate` has written it already, to its one place (the owner, 20 Dec
    2026, his ruling 2a on report 01c)."""
    if report.get("purpose") == NEW_FEATURE:
        raise ValueError(f"{WRITTEN_BY_EVALUATE}. `write` writes none. Nothing is written.")
    if name is None:
        raise ValueError("a report needs a name: only a new feature's report is named by the harness")
    return _save(report, folder, name)


def _save(report: dict, folder, name: str) -> tuple[Path, Path]:
    """<folder>/<name>.json and <name>.md, neither written over an earlier one."""
    folder = Path(folder)
    json_path, md_path = folder / f"{name}.json", folder / f"{name}.md"
    if md_path.exists():
        raise results.ResultExistsError(f"{md_path} is already there. A report is never written over.")
    results.write_new(json_path, _plain(report))
    with open(md_path, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(markdown(report) + "\n")
    return json_path, md_path
