"""
The rules of the one-time 2016-2021 test of the existing score (registry
ws-00.yaml, WS00-H2016), as functions. The run itself is
research/workstreams/phase-1/ws00_h2016_run.py: it runs once, on the owner's go.

Every rule here is the registration's, with the place it comes from:

  THE WINDOW      dates: a month counts at a hold only if its whole hold ends
                  before that index's stored window starts (S&P 500: 1 Sep
                  2021; S&P 400: 28 Jul 2021). `months_that_count`.
  GATE 1          gates_checked_before_any_return_is_read (1): the rebuilt
                  COMPANY count within 5 of 500 and within 12 of 400; a second
                  share class is not a company. `membership_gate`.
  GATE 2          (2): at least 90% of the companies have a composite score
                  and an entry price. `coverage_gate`, `has_entry_price`.
                  A month that fails either gate is left out. The window's
                  first month is the first that passes; a month that fails
                  before it is listed and does not count; with more than a
                  fifth of the window's months out the index is "not
                  reliable" and shows no number (the owner, 10 Dec 2026;
                  rulings_on_the_three_points_10_dec_evening, d and e).
                  `gates`, `why_not_reliable`, `kept_as_not_reliable`.
  COMPARABILITY   comparability_check: valuation coverage under 60%, or
                  momentum missing for more than 20% of the scored names in
                  more than 20% of the months, and the main result is "not
                  comparable to the baseline". Missing is "no twelve-month
                  momentum": fewer than 253 bars handed to the engine (the
                  same entry, a). `bars_handed`, `comparability`.
  THE ONE VERDICT primary_test, the_placebo_bar_added_8_dec and
                  rulings_on_the_open_points_8_dec_night (a): the composite at
                  21 trading days, one an index, held to BOTH bars (the exact
                  Student's t and the noise bar) and read in the three
                  sentences the owner fixed before the run
                  (rulings_before_stage_1_10_dec, j). `primary`, `reading`.
  FIGURES ONLY    every secondary test (rulings_before_stage_1_10_dec, g and
                  h): the mean IC and its dates and ONE t with its Student's
                  bar shown: the ordinary t at 21 trading days, the fixed
                  offset's t at 63 and 126; at 252 figures only; no verdict.
                  The overlapping t's at a long hold are kept for the result
                  file only. `figures`.
  FAILURES        secondary test (g): -30% and -100% on top of the return to
                  the last traded price, for a name gone inside the hold whose
                  going is a failure. `with_failure_figure`, `failure_reading`.
  THE NOISE       the seed 20162021, in parts [20162021, 500 or 400, block].
                  `seed_for`.

Functions on tables that are handed in. Nothing here reads a price file or
opens the returns door.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from research.lab import membership, placebo, stats

STORED_WINDOW_STARTS = {"sp500": date(2021, 9, 1), "sp400": date(2021, 7, 28)}      # registry WS00-H2016, dates
SEED = 20162021                 # registry WS00-H2016, the_placebo_bar_added_8_dec (a): written there before any number was drawn
INDEX_PART = {"sp500": 500, "sp400": 400}
STEP = 21
HOLDS = (21, 63, 126, 252)
COVERAGE_AT_LEAST = 0.90
VALUATION_AT_LEAST = 0.60
MOMENTUM_MISSING_OVER = 0.20
MONTHS_OVER = 0.20
FAILURE_FIGURES = {"-30%": 0.30, "-100%": 1.00}
SCORED = "scored"               # research.lab0.rebuild.SCORED
FACTOR_COLUMNS = {"valuation": "f_valuation_corrected", "growth": "f_growth", "profitability": "f_profitability", "momentum": "f_momentum"}
NOT_COMPARABLE = "not comparable to the baseline"
NOT_RELIABLE = "not reliable"
# The verdict's words (the owner, 10 Dec 2026, fixed in the registry before the run; a test holds them to its text).
WORKED = "the composite worked in 2016-2021 (supporting evidence, not a clean holdout)"
NOT_SHOWN = "not shown in 2016-2021"
WRONG_WAY = "the composite worked the wrong way in 2016-2021"
NO_VERDICT = "no verdict"
NOT_CALIBRATED = "not calibrated"
REGISTRY = Path(__file__).resolve().parents[1] / "registry" / "ws-00.yaml"
_NTH = {3: "3rd", 6: "6th"}


# The owner, 10 Dec 2026 (registry, rulings_on_the_three_points_10_dec_evening, a): "'momentum missing' means no twelve-month
# momentum (fewer than 253 bars handed to the engine)". The engine's own line: engine.screener.MOMENTUM_12_1_LOOKBACK_DAYS + 1.
# A test holds this number to the engine's constant and to the engine's own function.
TWELVE_MONTH_BARS = 253
MOMENTUM_MISSING_MEANS = ("no twelve-month momentum: fewer than 253 bars handed to the engine (the owner, 10 Dec 2026). A name the engine scored "
                          "on its six-month fallback has a momentum score and still counts as missing")
# The same ruling, (b): one figure added, with no verdict, on "February 2017 to the window's end (the months where every name
# has a full year)". The label of the first such month entered.
FULL_YEAR_FROM = "2017-02"


def bars_handed(prices, as_of: date) -> int:
    """How many bars the engine's momentum reads for a name on `as_of`: the rows of the closes handed over that fall inside
    the engine's own look-back (engine.screener.MOMENTUM_LOOKBACK_DAYS calendar days), cut by the engine's own function
    (engine.price_history.window, as engine.screener_history.historical_raw_data cuts them). Days are counted; no close is
    read."""
    from engine import price_history, screener

    if prices is None or not len(prices):
        return 0
    return int(len(price_history.window(prices, as_of - timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS), as_of)))


def seed_for(index: str) -> list[int]:
    """The noise seed's parts for one index: block c is drawn from [20162021, 500 or 400, c]."""
    return [SEED, INDEX_PART[index]]


# --- the window --------------------------------------------------------------------------------------------------

def months_that_count(months: list, trading_days: list[date], hold: int, stored_start: date) -> list:
    """The months whose whole hold of `hold` trading days ENDS BEFORE the day the index's stored window
    starts. A month whose hold runs off the calendar, or whose entry day is not a trading day, does not
    count."""
    out = []
    for month in months:
        at = bisect_left(trading_days, month.entry)
        if at >= len(trading_days) or trading_days[at] != month.entry or at + hold >= len(trading_days):
            continue
        if trading_days[at + hold] < stored_start:
            out.append(month)
    return out


def has_entry_price(stretches: list[dict], entry: date, *, max_gap_days: int = 10) -> bool:
    """Whether the returns door would find an entry price: the latest stretch that has started holds a bar
    within `max_gap_days` of the entry day (research.lab.returns.forward_return's own rule). Which days
    have a bar is read; no close is."""
    ordered = sorted(stretches or [], key=lambda stretch: stretch["closes"].index[0])
    started = [stretch for stretch in ordered if stretch["closes"].index[0] <= entry]
    if not started:
        return False
    days = list(started[-1]["closes"].index)
    return days[bisect_right(days, entry) - 1] >= entry - timedelta(days=max_gap_days)


# --- the gates ---------------------------------------------------------------------------------------------------

def companies_of(keys) -> list[str]:
    """A month's member COMPANIES: its keys less the second share classes, which are never priced by design
    (Phase 0's set D holds none of them either)."""
    return sorted(set(keys) - membership.SECOND_CLASSES)


def membership_gate(index: str, members: dict) -> dict:
    """{month: {"keys", "companies", "passes"}}: the company count within 5 of 500 or within 12 of 400."""
    out = {}
    for label, keys in sorted(members.items()):
        companies = membership.company_count(set(keys))
        out[label] = {"keys": len(set(keys)), "companies": companies, "passes": membership.within_gate(index, companies)}
    return out


def has_a_score(scores: pd.DataFrame) -> pd.Series:
    """The rows that have a composite score: scored, with the corrected composite there."""
    return (scores["status"] == SCORED) & scores["score_corrected"].notna()


def coverage_gate(members: dict, scores: pd.DataFrame, priced: dict) -> dict:
    """{month: {"companies", "with_a_score", "with_an_entry_price", "with_both", "coverage", "passes"}}: at
    least 90% of the month's companies have a composite score AND an entry price.

    scores   one row a name a month (month, key, status, score_corrected, ...)
    priced   {(month, key): whether the name has an entry price}"""
    scored = set(zip(scores["month"][has_a_score(scores)], scores["key"][has_a_score(scores)]))
    out = {}
    for label, keys in sorted(members.items()):
        companies = companies_of(keys)
        with_score = [key for key in companies if (label, key) in scored]
        with_price = [key for key in companies if priced.get((label, key), False)]
        both = [key for key in with_score if priced.get((label, key), False)]
        coverage = len(both) / len(companies) if companies else 0.0
        out[label] = {"companies": len(companies), "with_a_score": len(with_score), "with_an_entry_price": len(with_price),
                      "with_both": len(both), "coverage": coverage, "passes": coverage >= COVERAGE_AT_LEAST}
    return out


def gates(membership_by_month: dict, coverage_by_month: dict) -> dict:
    """The months that pass both gates, in calendar order; the window's first month (the first that passes, `dates`: "The
    start is fixed by the gates"); the months that fail a gate BEFORE it, which are listed, are not in the window and do not
    count; the months that fail a gate from the first month onward, which do; and whether the index is reliable: no more than
    a fifth of the window's months fail (the owner, 10 Dec 2026: "months that fail a gate before the window's first month are not
    in the window and do not count; they are listed. Every month from the start onward counts, failures included.").

    months                 every month handed in (the months that count by the calendar)
    before_the_window      the months before the first month; each failed a gate
    months_in_the_window   the months from the first month onward, failures included
    failing, share_failing of the window's months
    which_gate_failed      {month: ["membership"] and/or ["coverage"]} for every month that failed, in the window or before it
    With no month passing there is no window: nothing is in it and the index is not reliable."""
    labels = sorted(membership_by_month)
    which = {label: [name for name, table in (("membership", membership_by_month), ("coverage", coverage_by_month)) if not table[label]["passes"]]
             for label in labels}
    passing = [label for label in labels if not which[label]]
    first = passing[0] if passing else None
    window = [label for label in labels if first is not None and label >= first]
    before = [label for label in labels if label not in window]
    failing = [label for label in window if which[label]]
    return {"months": len(labels), "before_the_window": before, "first_month": first, "months_in_the_window": len(window), "passing": passing,
            "failing": failing, "share_failing": len(failing) / len(window) if window else None,
            "which_gate_failed": {label: found for label, found in which.items() if found},
            "reliable": membership.reliable(n_failing=len(failing), n_months=len(window))}


def why_not_reliable(found: dict) -> str | None:
    """Why an index is "not reliable", in words that can be printed in the place of its number; None for a reliable one.
    `found` is what `gates` returns."""
    if found["reliable"]:
        return None
    if not found["months_in_the_window"]:
        return "no month passes the gates, so there is no window"
    return (f"{len(found['failing'])} of the {found['months_in_the_window']} months from the window's first month ({found['first_month']}) "
            f"fail a gate, more than a fifth: {', '.join(found['failing'])}")


def kept_as_not_reliable(made: dict, found: dict, *, figures: tuple = ("primary_test", "secondary_tests")) -> dict:
    """An index's result as it is written when the index is "not reliable" (the owner, 10 Dec 2026: "an index that is 'not
    reliable' prints 'not reliable' and why, not its number; the number is kept in the result file under that label"). Every
    figure of the index, the secondary ones included, is moved under one key that carries the label; where the figures were
    there is None; the reading and the label are "not reliable", with why. What is not a figure of the test (the months, the
    data check) stays where it is. `made` is not changed.

    made    one index's result as the run made it;  found    what `gates` returned for the index"""
    if found["reliable"]:
        raise ValueError("this index is reliable: its figures are its result and are not put under the label 'not reliable'")
    out = {key: value for key, value in made.items() if key not in figures}
    out.update({key: None for key in figures})
    out.update({"reading": NOT_RELIABLE, "label": NOT_RELIABLE, "why": why_not_reliable(found),
                "kept_under_the_label_not_reliable": {
                    "what_this_is": "the figures of an index that is not reliable: kept, not a result, in no line that is printed and "
                                    "not in the registry's result",
                    "the_comparability_label": made.get("label"),      # where both labels apply, "not reliable" is the one given
                    **{key: made[key] for key in figures if key in made}}})
    return out


# --- comparability -----------------------------------------------------------------------------------------------

def comparability(scores: pd.DataFrame) -> dict:
    """The comparability check on the member rows of the months that pass the gates (handed in), over the
    rows that have a composite score, before any return is read.

    (a) valuation coverage, measured as WS00-M1 measured it: the share of those rows with a valuation
        score. Under 60% fails.
    (b) momentum: missing for more than 20% of a month's scored names in more than 20% of the months fails.
        MISSING IS "NO TWELVE-MONTH MOMENTUM": fewer than 253 bars handed to the engine (the owner, 10 Dec 2026; the column
        `bars_handed`, from `bars_handed` above). A name the engine scored on its six-month fallback counts as missing.

    Shown beside it, judging nothing: the same count by "no momentum score at all" (the reading the code had before his
    ruling), the scored rows with a full year of bars and no momentum score (expected to be none), and the scored rows
    without a full year that have a momentum score (the fallback). A scored row with no count of its bars is an error."""
    scored = scores[has_a_score(scores)]
    if scored["bars_handed"].isna().any():
        raise ValueError(f"{int(scored['bars_handed'].isna().sum())} scored row(s) have no count of the bars handed to the engine: the "
                         "momentum half of the comparability check cannot be made")
    valuation = float(scored["f_valuation_corrected"].notna().mean()) if len(scored) else 0.0
    no_year, no_score = scored["bars_handed"].astype(int) < TWELVE_MONTH_BARS, scored["f_momentum"].isna()

    def by_month(flags: pd.Series) -> tuple[dict, list, float]:
        shares = {label: float(found.mean()) for label, found in flags.groupby(scored["month"], sort=True)}
        over = [label for label, share in shares.items() if share > MOMENTUM_MISSING_OVER]
        return shares, over, (len(over) / len(shares) if shares else 1.0)

    missing, over, share_over = by_month(no_year)
    at_all, at_all_over, at_all_share = by_month(no_score)
    valuation_passes, momentum_passes = valuation >= VALUATION_AT_LEAST, share_over <= MONTHS_OVER
    passes = bool(valuation_passes and momentum_passes)
    return {"scored_name_dates": int(len(scored)), "valuation_coverage": valuation, "valuation_passes": bool(valuation_passes),
            "momentum_missing_means": MOMENTUM_MISSING_MEANS,
            "momentum_missing_by_month": missing, "months_with_momentum_missing_for_more_than_a_fifth": over,
            "share_of_months": share_over, "momentum_passes": bool(momentum_passes), "passes": passes,
            "label": None if passes else NOT_COMPARABLE,
            "beside_it_no_momentum_score_at_all": {
                "what_this_is": "the same count where 'missing' is no momentum score at all, the reading the code had before the owner's "
                                "ruling of 10 Dec 2026; shown, it judges nothing",
                "by_month": at_all, "months_over_a_fifth": at_all_over, "share_of_months": at_all_share},
            "scored_rows_with_a_full_year_of_bars_and_no_momentum_score": int((~no_year & no_score).sum()),
            "scored_rows_without_a_full_year_that_have_a_momentum_score": int((no_year & ~no_score).sum())}


def coverage_tables(scores: pd.DataFrame) -> dict:
    """Coverage per factor, per month and per sector, over the member rows handed in, whatever the gates
    say (gates_checked_before_any_return_is_read, 3)."""
    scored = scores[has_a_score(scores)]

    def share(rows: pd.DataFrame) -> dict:
        return {"rows": int(len(rows)), **{factor: float(rows[column].notna().mean()) if len(rows) else None
                                           for factor, column in FACTOR_COLUMNS.items()},
                "all_four": float(rows[list(FACTOR_COLUMNS.values())].notna().all(axis=1).mean()) if len(rows) else None}

    return {"member_rows": int(len(scores)), "with_a_composite_score": int(len(scored)),
            "share_with_a_composite_score": float(len(scored) / len(scores)) if len(scores) else None,
            "of_the_scored": share(scored),
            "by_month": {label: {"member_rows": int(len(rows)), "with_a_composite_score": int(has_a_score(rows).sum()),
                                 **{k: v for k, v in share(rows[has_a_score(rows)]).items() if k != "rows"}}
                         for label, rows in scores.groupby("month", sort=True)},
            "by_sector": {str(sector): share(rows) for sector, rows in scored.groupby("sector_bucket", sort=True, dropna=False)},
            # every member row of a sector, scored or not (a row with no sector is under "no sector")
            "members_by_sector": {sector: {"member_rows": int(len(rows)), "with_a_composite_score": int(has_a_score(rows).sum()),
                                           "share_with_a_composite_score": float(has_a_score(rows).mean())}
                                  for sector, rows in scores.assign(sector_bucket=scores["sector_bucket"].where(scores["sector_bucket"].notna(), "no sector"))
                                  .groupby("sector_bucket", sort=False)},
            "status": {str(status): int(count) for status, count in scores["status"].value_counts(dropna=False).items()}}


# --- the failure sensitivity check (secondary test g) -------------------------------------------------------------

def with_failure_figure(return_pct: float, figure: float) -> float:
    """The registered way a failure figure is applied: ON TOP of the return to the last traded price,
    (1 + return) x (1 - figure) - 1, in percent."""
    return ((1.0 + return_pct / 100.0) * (1.0 - figure) - 1.0) * 100.0


def failure_reading(key: str, *, ends: str | None, why: str | None, failed_by_log: set, shut_out: set, ruled_gone: set) -> str | None:
    """How the going of a name that is gone inside a hold reads, by secondary test (g)'s words:
    "a failure by the log" (a removal of the key reads as failed or delisted), "a failure at a gap" (the
    stretch the hold ends on ends "gone" at a bankruptcy gap, or is ruled gone, and no removal of the key
    reads as a takeover, a merger or a rename), or None: not a failure.

    ends, why   of the stretch the hold ends on (research.lab.series.own_stretches)"""
    if key in failed_by_log:
        return "a failure by the log"
    at_a_gap = ends == "gone" and (str(why or "").startswith("a gap of") or key in ruled_gone)
    if at_a_gap and key not in shut_out:
        return "a failure at a gap"
    return None


# --- the figures and the one verdict ------------------------------------------------------------------------------

def _engines_bar(dates: int | float | None, shared_between: int = 1):
    """The engine's own figure, shown beside the exact bar (long_holds_and_the_bar_amended_8_dec, d)."""
    from engine import screener_validation as validation

    if dates is None or dates < 2:
        return None
    if shared_between > 1:
        return float(validation.bonferroni_t_threshold(shared_between, df=dates - 1))
    return float(validation.t_critical(0.05, dates - 1))


def primary(ics: dict, noise_ts: list) -> dict:
    """THE PRIMARY TEST of one index: the composite's mean IC and its t at 21 trading days on the months
    that pass the gates, held to BOTH bars. What the owner asked to be reported is all here: both bars, the t,
    and the share of the noise beyond it."""
    found = stats.summarise(ics, step=STEP, horizon=STEP)
    both = placebo.judged(found["t"], found["t_bar_exact"], noise_ts)
    return {"n_dates": found["n_dates"], "mean_ic": found["mean"], "sd": found["sd"], "t": found["t"], "t_newey_west": found["t_newey_west"],
            "share_positive": found["share_positive"], "students_bar": found["t_bar_exact"], "engines_bar": found["t_bar_engine"],
            "noise_bar": both["noise_bar"], "noise_bar_interval": both["noise_bar_interval"], "noise_features": both["noise_features"],
            "noise_features_with_a_t": both["noise_features_with_a_t"], "clears_both": both["clears_both"],
            "share_of_noise_beyond_the_t": both["share_of_noise_beyond_the_t"],
            "share_of_noise_beyond_the_students_bar": both["share_of_noise_beyond_the_students_bar"],
            "by_date": {day.isoformat(): ics[day] for day in sorted(ics)}}


def reading(mean_ic, *, clears_both: bool, comparable: bool, reliable: bool) -> str:
    """THE VERDICT, in the words the owner fixed in the registry before the run (10 Dec 2026;
    rulings_before_stage_1_10_dec, j): positive and beyond both bars, WORKED; not beyond both bars, either
    sign, NOT_SHOWN; negative and beyond both bars, WRONG_WAY. "Not reliable" and "not comparable to the
    baseline", registered on 3 Dec, take the place of any of the three."""
    if mean_ic is None:
        return "not run: no mean IC"                 # limits_known_in_advance: "reported as not run, with the reason"
    if not reliable:
        return NOT_RELIABLE
    if not comparable:
        return NOT_COMPARABLE
    if not clears_both:
        return NOT_SHOWN
    return WORKED if mean_ic > 0 else WRONG_WAY


def _noise_shown(t, students_bar, noise_ts) -> dict:
    if noise_ts is None:
        return {}
    both = placebo.judged(t, students_bar, noise_ts)
    return {"noise_bar_shown": both["noise_bar"], "noise_bar_interval": both["noise_bar_interval"],
            "noise_features_with_a_t": both["noise_features_with_a_t"],
            "share_of_noise_beyond_the_t": both["share_of_noise_beyond_the_t"],
            "share_of_noise_beyond_the_students_bar": both["share_of_noise_beyond_the_students_bar"]}


def figures(ics: dict, *, hold: int, first_month: str, noise_ts: list | None = None, shared_between: int = 1) -> dict:
    """A SECONDARY TEST'S FIGURES, with no verdict (the owner, 8 Dec 2026, that night; and 10 Dec: "each
    secondary figure shows its t with its Student's bar (the fixed-offset t at 63 and 126); no Newey-West
    or platform t at long holds, as ruled before"). ONE t a figure. Each bar registered for it is shown
    beside its t; nothing is said to clear or not to clear one.

    hold 21         the mean IC on every month and the ordinary t; the exact Student's bar (at 5% shared
                    between `shared_between` tests) and the engine's figure, shown. No Newey-West t.
    hold 63, 126    the FIXED OFFSET's mean IC and ordinary t (the window's first month and every 3rd or
                    6th month after it), its exact Student's bar shown, the other offsets beside it. The
                    two overlapping t's on every month are kept under "on_every_month_not_calibrated"
                    FOR THE RESULT FILE ONLY, marked "not calibrated" (the owner, 8 Dec: "out of the report;
                    keep them in the result files only"): they are in no line a report shows.
    any other hold  figures only: the mean IC at each offset
    noise_ts        the t of every noise feature at this hold, where a noise bar is shown for the figure"""
    every = stats.summarise(ics, step=STEP, horizon=hold)
    by_date = {day.isoformat(): ics[day] for day in sorted(ics)}
    if hold <= STEP:
        n = every["n_dates"]
        bar = stats.students_t_bar(n - 1, alpha=0.05 / shared_between) if n >= 2 else None
        return {"judged_on": "every month", "n_dates": n, "mean_ic": every["mean"], "sd": every["sd"], "t": every["t"],
                "share_positive": every["share_positive"], "shared_between": shared_between,
                "students_bar_shown": bar, "engines_bar_shown": _engines_bar(n, shared_between), **_noise_shown(every["t"], bar, noise_ts),
                "verdict": NO_VERDICT, "by_date": by_date}
    apart = stats.non_overlapping(ics, first_month=first_month, step=STEP, horizon=hold)
    kept = {"calibration": NOT_CALIBRATED, "n_dates": every["n_dates"], "mean_ic": every["mean"], "t_platform": every["t"],
            "t_newey_west": every["t_newey_west"], "the_bar_they_were_held_to": every["t_bar_exact"], "by_date": by_date}
    if not apart["t_given"]:
        return {"judged_on": "figures only: the mean IC at each offset",
                "offsets": [{"offset": one["offset"], "first_month": one["first_month"], "n_dates": one["n_dates"], "mean_ic": one["mean"]}
                            for one in apart["by_offset"]],
                "on_every_month_not_calibrated": kept, "verdict": NO_VERDICT}
    fixed = apart["by_offset"][apart["fixed_offset"]]
    return {"judged_on": f"the fixed offset: the window's first month and every {_NTH.get(apart['every'], str(apart['every']) + 'th')} month after it",
            "first_month": first_month, "n_dates": fixed["n_dates"], "dates": [day.isoformat() for day in fixed["dates"]],
            "mean_ic": fixed["mean"], "sd": fixed["sd"], "t": fixed["t"], "students_bar_shown": fixed["t_bar"],
            "engines_bar_shown": _engines_bar(fixed["n_dates"]), **_noise_shown(fixed["t"], fixed["t_bar"], noise_ts),
            "other_offsets": [{"offset": one["offset"], "first_month": one["first_month"], "n_dates": one["n_dates"], "mean_ic": one["mean"],
                               "t": one["t"], "dates": [day.isoformat() for day in one["dates"]]}
                              for one in apart["by_offset"] if one["offset"] != apart["fixed_offset"]],
            "on_every_month_not_calibrated": kept, "verdict": NO_VERDICT}


# --- the run script's own words, a key's ticker, and two results set side by side (the fix of 10 Dec, that night) ------

def ticker_of(past: dict, new: dict):
    """The function that gives a key its ticker, from the two tables of members alone: a past member's row ({key: {"ticker"}},
    ws-00/past_members.csv), else a new member's (new_members.csv), else the key itself.

    It is made from the tables, so the run script's World has it from the moment it is made. Until 10 Dec 2026 it was set
    where stage 1 sets up its scoring, and stage 2, in a process of its own, stopped at its data check for want of it."""
    def found(key: str) -> str:
        return past[key]["ticker"] if key in past else new[key]["ticker"] if key in new else key
    return found


STAGES = ("gates", "run")
THE_SMOKES_WORDS = "--smoke gates --folder <a folder>, then, as a second command, --smoke run --folder <the same folder>"


def asked(args) -> dict:
    """What the run script is asked to do, from its arguments and nothing else:

      {"mode": "plan"}                                no argument: the plan, which reads no price, score or return
      {"mode": "go", "stage": "gates" | "run"}        --go gates, --go run: a stage of the test itself, on the owner's go
      {"mode": "smoke", "stage": ..., "folder": ...}  --smoke gates --folder F, --smoke run --folder F: ONE command of the smoke
      {"mode": "stop", "why": ...}                    anything else. Nothing is run.

    The smoke is two commands that share a folder and nothing else, as the two stages of the real run share two kinds of
    file and nothing else (the owner, 10 Dec 2026). Its stage follows the word --smoke, and --smoke is never read together with
    --go, so no slip in the smoke's words can start a stage of the test."""
    args = [str(arg) for arg in args]
    if not args:
        return {"mode": "plan"}

    def stop(why: str) -> dict:
        return {"mode": "stop", "why": why}

    if "--smoke" in args and "--go" in args:
        return stop("--smoke and --go are not given together")
    if args[0] == "--go":
        if len(args) != 2 or args[1] not in STAGES:
            return stop("--go takes 'gates' or 'run' and nothing else")
        return {"mode": "go", "stage": args[1]}
    if args[0] == "--smoke":
        if len(args) != 4 or args[1] not in STAGES or args[2] != "--folder" or not args[3].strip() or args[3].startswith("--"):
            return stop(f"the smoke is two commands: {THE_SMOKES_WORDS}")
        return {"mode": "smoke", "stage": args[1], "folder": args[3]}
    return stop(f"words this script does not know: {' '.join(args)}")


def same_but_for(first, second, names_the_run) -> dict:
    """Two results set side by side, value for value: {"the_same", "values_compared", "differences", "not_compared"}.

    names_the_run   the places (as "run.repo_commit") that name a run and not what it found. They are not compared, and
                    they are listed.

    Every other value must be EXACTLY the same: no tolerance, a list by its places, a number never equal to the same
    number as text, True never equal to 1. A place that only one side has is a difference ("not there")."""
    names_the_run = set(names_the_run)
    missing = "not there"
    differences, compared, skipped = [], 0, set()

    def walk(a, b, where: str) -> None:
        nonlocal compared
        if where in names_the_run:
            skipped.add(where)
            return
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b), key=str):
                walk(a.get(key, missing) if key in a else missing, b.get(key, missing) if key in b else missing, f"{where}.{key}" if where else str(key))
            return
        if isinstance(a, list) and isinstance(b, list):
            for place in range(max(len(a), len(b))):
                walk(a[place] if place < len(a) else missing, b[place] if place < len(b) else missing, f"{where}[{place}]")
            return
        if isinstance(a, (dict, list)) and b == missing or isinstance(b, (dict, list)) and a == missing:
            # one side has a whole part the other lacks: each of its values is named
            whole, empty = (a, type(a)()) if b == missing else (b, type(b)())
            if not whole:
                differences.append({"where": where, "first": a if b == missing else missing, "second": missing if b == missing else b})
                return
            walk(whole if b == missing else empty, empty if b == missing else whole, where)
            return
        compared += 1
        if type(a) is not type(b) or a != b:
            differences.append({"where": where, "first": a, "second": b})

    walk(first, second, "")
    return {"the_same": not differences, "values_compared": compared, "differences": differences, "not_compared": sorted(skipped)}
