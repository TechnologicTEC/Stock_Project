"""What the identity cuts change (the owner, 7 Dec 2026: "Measure what the cuts
change (member months, and the 2021-26 baselines) as their own step, with its
commit. Do not fold it into P1-C3."). Written and committed before it is run.

SECOND RUN, changed before it is made (the owner, 7 Dec 2026, 11pm: "Aspen: a cut,
by rule A ... Measure the cuts again with Aspen included, at its commit").
The first run's result is kept as results/identity_cuts_effect_run1.json.
What changed in this script, all of it for Aspen: its cut is not an end or a
start of the key's own bars but a day no return crosses, inside one price
file (two rows of price_pieces.csv). So "the cuts" now take in the keys whose
rows of price_pieces.csv were added; Part 2 no longer counts lost own days
alone but asks the lab's own rules what each member month is handed and
whether each hold is broken, before the cuts and with them; Part 3 hands the
engine the bars the loader's rule leaves on each scoring day. The first
run's "suggestion" for Aspen is gone: it is a cut now.

THE CUTS are the rows of series_rulings.csv added on 7 Dec 2026 on his ruling
(CR, SW; WRK, CCE; NE, CLB, INFO, SPWR, UNIT, NAVI) and the two rows of
price_pieces.csv added for Aspen (AZPN). "Before the cuts" is the two tables
as they stood at commit 496f632, read out of git into temporary files; "with
the cuts" is the tables as they stand. Nothing else differs between the two.

PART 1. THE COUNT AGAIN, with the rule as the lab now applies it
(research.lab.identity.flag): a day before the first dated list is never
flagged, and two numbers ruled the same shares are one company. For every key
of the two membership tables: its own traded days WITH THE CUTS, the company
number of each day as the first count took it (identity_rule_count.py), and
how each day is flagged. Reported as the first count was: the days flagged
each way, the first and last, and the member months handed a flagged bar.
  SAID BEFOREHAND, what should be left (a count, not a pass mark): Aspen
  (AZPN: not the same shares, not ruled a cut; with the owner); Realogy (RLGY: its
  number is a subsidiary's; a question about the number); Apollo, Ferguson,
  Marvell and Roivant (APO, FERG, MRVL, ROIV: flagged on days from 2021 that
  his answer did not name); and Q and SKYD (cut already by the lab's pieces:
  the count takes a day's number from a list of dates and does not know which
  side of that cut the day is on). Any other key left is listed first.
  AZPN is cut now and is still expected in this list, for the reason Q and
  SKYD are: the count does not know about cuts.

PART 2. WHAT THE CUTS TOUCH, FROM DATES ONLY. For each cut key, the own
traded days it loses, and for each of its member months, by the lab's own
rules applied to the key's stretches before the cuts and with them:
  - WHAT THE LOADER HANDS OVER on the scoring day (research.lab.loader
    .segment_closes: the bars since the last cut): the newest bar handed is
    not the one it was (the price in the market cap);
  - a bar handed before, in the 400 calendar days up to the scoring day, is
    not handed now (the engine's momentum look-back);
  - at 21, 63, 126 and 252 trading days: THE HOLD IS BROKEN NOW AND WAS NOT
    BEFORE. A hold is broken when the stretch that prices the entry day, run
    on through joins shown to be the same shares, ends before the hold's
    last day (the returns door's own rule): the name is gone at its last bar,
    or the hold has no return. And apart: the entry day has no bar now and
    had one before. The market's trading days are AAPL's traded days.
Each split at 1 September 2021. Days only: no close is compared.

PART 3. THE 2021-26 BASELINES. From Phase 0's saved monthly panels (the S&P
400 month entered on 2 August 2021 dropped as the file is read: the lock).
For every row of a cut key:
  THE CHECK FIRST. Scored through the lab's loader from Phase 0's own inputs
  with no cut, the nine compared values must be the saved row's; and scored
  with every registered correction and no cut, they must be the corrected
  panel's (the saved panel with the rows the corrections-together measurement
  changes, taken from that measurement's own code). Any difference: STOP.
  Nothing further is measured.
  THEN, scored again with the bars the cuts leave on each scoring day: of
  Phase 0's own bars, those from the first day of the segment the lab's
  loader hands over that day, and none after the key's last own day; none at
  all where the lab hands none. Phase 0's way and with every correction.
  THE 21-DAY RETURN of a true member's row whose hold is broken now and was
  not before is taken from the lab's returns door on the lab's own files,
  without the cuts and with them. Where the two differ, the row's saved return is replaced by the
  one with the cut (or by none). Only rows entered from 1 September 2021
  exist here.
The baseline (WS00-F1: the four-factor composite on true members, corrected
market cap, total return, 21 trading days) is given four ways, side by side:
the saved panel; the saved panel with the cuts; every correction; every
correction with the cuts. The first and third must be the figures on file
(results/corrections_together_effect.json at commit 0f2f30f: +0.0274 (t 1.80)
and +0.0268 (t 1.78) for the S&P 500; +0.0200 (t 1.47) and +0.0207 (t 1.53)
on 59 months for the S&P 400) or the script says so and stops.

No return dated before 1 September 2021 is computed or read and no score for
an earlier date. No Phase 0 file is changed. WS00-H2016 is not touched.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/identity_cuts_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import sirius_row_check as rows_check  # noqa: E402  (starts on the scratch database; the corrections-together measurement, watched)

import csv  # noqa: E402
import dataclasses  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from bisect import bisect_left, bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import price_history, screener, universe  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, identity, loader, locks, paths, prices, results, returns, split_lists  # noqa: E402
from research.lab.features import existing  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest, past_prices, sectors  # noqa: E402
from research.lab0 import identity as phase0_identity  # noqa: E402

together = rows_check.together
first = together.first
cover = together.cover
HERE = cover.HERE
OUT = HERE / "results" / "identity_cuts_effect.json"
RULINGS = "research/workstreams/phase-1/series_rulings.csv"
BEFORE_THE_CUTS = "496f632"                         # the last commit before the ten rows were added
ON_FILE = HERE / "results" / "corrections_together_effect.json"
COMPARED = tuple(first.COMPARED)
LOOK_BACK = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
PIECES = "research/workstreams/phase-1/price_pieces.csv"
EXPECTED_LEFT = ("APO", "AZPN", "FERG", "MRVL", "Q", "RLGY", "ROIV", "SKYD")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def rulings_of(content: str) -> dict[str, dict]:
    return {row["key"]: row for row in csv.DictReader(io.StringIO(content))}


def bounds(row: dict) -> dict:
    return {"not_before": date.fromisoformat(row["not_before"]) if row["not_before"] else None,
            "not_after": date.fromisoformat(row["not_after"]) if row["not_after"] else None}


def kept(day: date, cut: dict) -> bool:
    return (cut["not_before"] is None or day >= cut["not_before"]) and (cut["not_after"] is None or day <= cut["not_after"])


def handed_days(stretches: list[dict], as_of: date) -> list[date]:
    """The days of the bars the lab's loader hands over on a scoring day: the segment since the last cut."""
    return list(loader.segment_closes(stretches, as_of)[0].index)


def chain_end(stretches: list[dict], entry: date, last: date) -> date | None:
    """The last bar a hold from `entry` to `last` can reach, by the returns door's own rule: the stretch
    that prices the entry day (the latest one that has started), run on through every join shown to be
    the same shares that falls inside the hold. None where the name has no bar by the entry day."""
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    started = [k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] <= entry]
    if not started:
        return None
    k = started[-1]
    while ordered[k]["ends"] == "joins the next" and k + 1 < len(ordered) and ordered[k + 1]["closes"].index[0] <= last:
        k += 1
    return ordered[k]["closes"].index[-1]


def broken(stretches: list[dict], entry: date, last: date) -> bool | None:
    """Whether the hold is broken (its chain of bars ends before its last day). None: no bar by the entry day."""
    end = chain_end(stretches, entry, last)
    return None if end is None else end < last


def touched(before: list[dict], now: list[dict], months: list[tuple], trading_days: list[date]) -> dict:
    """Part 2 for one key: what its member months lose, from the days of its stretches before the cuts and with them."""
    out = Counter()
    for as_of, entry, _universe, _month in months:
        part = "before_1_september_2021" if entry < locks.LOCK_DATE else "from_1_september_2021"
        was, is_ = handed_days(before, as_of), handed_days(now, as_of)
        if was and (not is_ or is_[-1] != was[-1]):
            out[f"latest_bar_lost_{part}"] += 1
        still = set(is_)
        if any(day > as_of - LOOK_BACK and day not in still for day in was):
            out[f"a_lost_bar_in_the_look_back_{part}"] += 1
        i = bisect_left(trading_days, entry)
        for horizon in returns.HORIZONS:
            if i + horizon >= len(trading_days) or trading_days[i] != entry:
                continue
            last = trading_days[i + horizon]
            b, n = broken(before, entry, last), broken(now, entry, last)
            if n is True and b is False:
                out[f"hold_of_{horizon}_broken_by_a_cut_{part}"] += 1
            if n is None and b is not None:
                out[f"no_bar_by_the_entry_day_{horizon}_{part}"] += 1
    return dict(sorted(out.items()))


def main() -> int:
    files = prices.default_files()
    now_text = files.rulings.read_text(encoding="utf-8")
    before_text = subprocess.run(["git", "show", f"{BEFORE_THE_CUTS}:{RULINGS}"], check=True, capture_output=True,
                                 cwd=HERE.parents[2]).stdout.decode("utf-8")
    before_rows, now_rows = rulings_of(before_text), rulings_of(now_text)
    if any(now_rows.get(key) != row for key, row in before_rows.items()):
        print("STOP: a ruling that was on file before the cuts has changed; this script measures the added rows only.")
        return 2
    pieces_now = files.pieces.read_text(encoding="utf-8")
    pieces_before = subprocess.run(["git", "show", f"{BEFORE_THE_CUTS}:{PIECES}"], check=True, capture_output=True,
                                   cwd=HERE.parents[2]).stdout.decode("utf-8")
    rows_before, rows_now = list(csv.DictReader(io.StringIO(pieces_before))), list(csv.DictReader(io.StringIO(pieces_now)))
    if rows_now[:len(rows_before)] != rows_before:
        print("STOP: a row of price_pieces.csv that was on file before the cuts has changed; this script measures the added rows only.")
        return 2
    piece_keys = sorted({row["key"] for row in rows_now[len(rows_before):]})
    cuts = {key: bounds(row) for key, row in now_rows.items() if key not in before_rows}
    cuts.update({key: {"not_before": None, "not_after": None, "a_day_no_return_crosses": True} for key in piece_keys})
    print(f"the cuts: {({key: (str(c['not_before'] or ''), str(c['not_after'] or ''), 'pieces' if c.get('a_day_no_return_crosses') else 'ruling') for key, c in cuts.items()})}",
          flush=True)

    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    carried = numbers.read_carried_on(HERE / "carried_on.csv")
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
                         for index in cover.INDEXES])
    months_of: dict[str, list[tuple]] = {}
    for row in members.itertuples():
        months_of.setdefault(row.key, []).append((the_day(row.as_of), the_day(row.entry), row.universe, row.month))
    trading_days = [day for day, _, _ in prices.own_bars("AAPL", files)]

    # ---- PART 1: the count again -----------------------------------------------------------------------
    history = phase0_identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    first_copy = history[0][0]
    one = identity.one_company(identity.read_pairs(identity.default_carried_on(), identity.default_same_shares()))
    spans: dict[str, dict | None] = {}

    def span_of(cik: str):
        if cik not in spans:
            spans[cik] = phase0_identity.listed_span(cik, history)
        return spans[cik]

    def number_on(key: str, day: date):
        found = {row["cik"] for row in earlier.get(key, []) if row["first_day"] <= day.isoformat() <= row["last_day"]}
        if len(found) > 1:
            return None
        return found.pop() if found else today.get(key)

    left = []
    for key in sorted(months_of):
        days = [day for day, _, _ in prices.own_bars(key, files)]
        flagged = {}
        for day in days:
            kind = identity.flag(day, number_on(key, day), span_of=span_of, first_copy=first_copy, together=one)
            if kind:
                flagged[day] = kind
        if not flagged:
            continue
        flagged_days = sorted(flagged)
        months = Counter()
        for as_of, entry, _universe, _month in months_of[key]:
            part = "before_1_september_2021" if entry < locks.LOCK_DATE else "from_1_september_2021"
            i = bisect_right(days, as_of)
            if i and days[i - 1] in flagged:
                months[f"latest_bar_flagged_{part}"] += 1
            if bisect_right(flagged_days, as_of) > bisect_right(flagged_days, as_of - LOOK_BACK):
                months[f"a_flagged_bar_in_the_look_back_{part}"] += 1
        by_kind = Counter(flagged.values())
        left.append({"key": key, "flagged_days": len(flagged), "by_kind": dict(by_kind), "first_flagged": flagged_days[0].isoformat(),
                     "last_flagged": flagged_days[-1].isoformat(), "member_months": len(months_of[key]),
                     "member_months_handed_a_flagged_bar": dict(months)})
    left_keys = [item["key"] for item in left]
    not_expected = sorted(set(left_keys) - set(EXPECTED_LEFT))
    print(f"PART 1. keys {len(months_of)} | still flagged {len(left)}: {left_keys} | not said beforehand: {not_expected} | "
          f"said beforehand and not flagged: {sorted(set(EXPECTED_LEFT) - set(left_keys))}", flush=True)

    # ---- PART 2: what the cuts touch, from dates ------------------------------------------------------
    with tempfile.TemporaryDirectory() as folder:
        before_path = Path(folder) / "series_rulings_before.csv"
        before_path.write_text(before_text, encoding="utf-8", newline="")
        before_pieces_path = Path(folder) / "price_pieces_before.csv"
        before_pieces_path.write_text(pieces_before, encoding="utf-8", newline="")
        files_before = dataclasses.replace(files, rulings=before_path, pieces=before_pieces_path)
        own_before = {key: [day for day, _, _ in prices.own_bars(key, files_before)] for key in cuts}
        stretches_before = {key: prices.stretches_for(key, files_before) for key in cuts}
    stretches_now = {key: prices.stretches_for(key, files) for key in cuts}
    own_now = {key: [day for day, _, _ in prices.own_bars(key, files)] for key in cuts}
    dates_part = {}
    for key in cuts:
        lost = sorted(set(own_before[key]) - set(own_now[key]))
        got = {"own_days_before": len(own_before[key]), "own_days_lost": len(lost),
               "first_lost": lost[0].isoformat() if lost else None, "last_lost": lost[-1].isoformat() if lost else None,
               "stretches_before": [(s["closes"].index[0].isoformat(), s["closes"].index[-1].isoformat(), s["ends"]) for s in stretches_before[key]],
               "stretches_now": [(s["closes"].index[0].isoformat(), s["closes"].index[-1].isoformat(), s["ends"]) for s in stretches_now[key]],
               "member_months": len(months_of.get(key, [])),
               "touched": touched(stretches_before[key], stretches_now[key], months_of.get(key, []), trading_days)}
        dates_part[key] = got
        print(f"PART 2. {key:5s} loses {got['own_days_lost']} own days ({got['first_lost']} to {got['last_lost']}) | "
              f"member months {got['member_months']} | {got['touched']}", flush=True)
    totals = Counter()
    for got in dates_part.values():
        totals.update(got["touched"])

    # ---- PART 3: the 2021-26 baselines ----------------------------------------------------------------
    fixes = split_lists.read_fixes(prices.default_fixes())
    past = {row["key"]: row for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", first.SNAPSHOT)), "api_cache.profile")
    submissions = paths.raw("edgar", "submissions")

    def filing_index(cik: str) -> dict:
        path = submissions / f"CIK{cik}.submissions.json.gz"
        return edgar_raw.read_json(path) if path.is_file() else {}

    # the sector profile, the bars, the facts and the ticker exactly as wrapped_match_phase0.py takes them
    todays = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    live = edgar_raw.ticker_map(json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8")))
    todays_profiles = sectors.profile_inputs(todays, profile_rows)
    known = [(str(filing_index(live[t]).get("sic") or ""), todays_profiles[t][0]) for t in todays if t in live and t in todays_profiles]
    known = [(sic, bucket) for sic, bucket in known if sic]
    profiles: dict[str, tuple | None] = {}

    def profile_of(key: str, _cik) -> tuple | None:
        if key not in profiles:
            if key in past:
                row = past[key]
                entry = filing_index(row["cik"])
                finnhub_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
                finnhub = json.loads(finnhub_path.read_text(encoding="utf-8")) if finnhub_path.is_file() else {}
                sec_names = [entry.get("name") or "", row["sec_title"], row["log_name"]]
                if finnhub.get("sector") and phase0_identity.names_agree(finnhub.get("name") or "", sec_names):
                    profiles[key] = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
                else:
                    bucket, _ = sectors.bucket_for_sic(entry.get("sic"), known)
                    profiles[key] = (bucket or screener.DEFAULT_SECTOR_BUCKET, entry.get("sicDescription") or None,
                                     entry.get("name") or row["sec_title"] or row["log_name"])
            else:
                profiles[key] = todays_profiles.get(key) or sectors.profile_inputs([key], profile_rows).get(key)
        return profiles[key]

    def bars_of(key: str):
        if key in past:
            return past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
                RuntimeError(f"{key}: bars not on disk")))[0]
        return price_history.get_history_df(key, first.PRICES_FROM, first.PRICES_TO)

    class WithTheCuts(loader.Phase0):
        """Phase 0's own inputs, with the bars the cuts leave on each scoring day."""

        def name(self, key, as_of, entry):
            handed = super().name(key, as_of, entry)
            if key not in cuts or not len(handed.prices):
                return handed
            lab_days = handed_days(stretches_now[key], as_of)
            if not lab_days:                                  # the lab hands no bar that day: nor is one of Phase 0's handed
                return dataclasses.replace(handed, prices=handed.prices.iloc[0:0], raw_close=None)
            first_day, last_own = lab_days[0], own_now[key][-1]
            keep = [first_day <= the_day(day) <= last_own for day in handed.prices.index]
            if all(keep):
                return handed
            left = handed.prices[keep]
            return dataclasses.replace(handed, prices=left, raw_close=handed.raw_close if len(left) and keep[-1] else None)

    def facts_of(folders):
        def read(cik: str) -> dict | None:
            for folder_name in folders:
                path = paths.raw(folder_name, "companyfacts") / f"CIK{cik}.json.gz"
                if path.is_file():
                    return edgar_raw.read_json(path)
            return None
        return read

    panels = {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)          # the lock: nothing earlier is kept
    wanted: dict = {}
    for frame in panels.values():
        for day, entry, key in zip(frame["date"], frame["entry"], frame["key"]):
            if key in cuts:
                wanted.setdefault(day, [entry, set()])[1].add(key)
    keys_in_panels = sorted({key for _, keys in wanted.values() for key in keys})
    print(f"PART 3. cut keys with rows in Phase 0's panels: {keys_in_panels} | months {len(wanted)}", flush=True)

    def scored(corrected: bool, with_the_cuts: bool) -> dict:
        source = (WithTheCuts if with_the_cuts else loader.Phase0)(
            corrected=corrected, today=today, earlier=earlier, carried=carried, fixes=fixes,
            facts_of=facts_of(("edgar", "edgar_phase1") if corrected else ("edgar",)), bars_of=bars_of,
            raw_and_split_of=first.raw_and_split, profile_of=profile_of,
            ticker_of=lambda key: past[key]["ticker"] if key in past else key)
        out = {}
        for day in sorted(wanted):
            entry, keys = wanted[day]
            table = existing.score_names({key: source.name(key, day, entry) for key in sorted(keys)}, day,
                                         market_cap="phase0 fixed" if corrected else "phase0")
            for row in table.to_dict("records"):
                out[(row["key"], day)] = {column: row[column] for column in COMPARED}
        return out

    print("the corrections-together measurement (its own code, watched), for the corrected panel", flush=True)
    corrected_result, corrected_rows = rows_check.measured(prices.default_fixes())
    corrected_panels = {}
    for index, frame in panels.items():
        replaced = frame.copy()
        for i, row in enumerate(replaced.to_dict("records")):
            values = corrected_rows[index].get((row["key"], row["date"]))
            if values is not None:
                for column, value in zip(COMPARED, values):
                    replaced.at[i, column] = value
        corrected_panels[index] = replaced

    def differing(scored_rows: dict, base: dict) -> list:
        out = []
        for index, frame in base.items():
            for row in frame.to_dict("records"):
                pair = (row["key"], row["date"])
                if pair in scored_rows:
                    columns = [column for column in COMPARED if not together.same(row[column], scored_rows[pair][column])]
                    if columns:
                        out.append((index, row["key"], row["date"], bool(row["in_D"]), columns))
        return out

    check_plain = differing(scored(False, False), panels)
    check_corrected = differing(scored(True, False), corrected_panels)
    print(f"THE CHECK: with no cut, rows that differ from the saved panel {len(check_plain)}; from the corrected panel {len(check_corrected)}",
          flush=True)
    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "the_cuts": {key: {k: (v.isoformat() if isinstance(v, date) else v) for k, v in cut.items()} for key, cut in cuts.items()},
              "before_the_cuts_is_commit": BEFORE_THE_CUTS,
              "part_1_the_count_again": {"keys": len(months_of), "still_flagged": left_keys, "not_said_beforehand": not_expected,
                                         "said_beforehand_and_not_flagged": sorted(set(EXPECTED_LEFT) - set(left_keys)), "each": left},
              "part_2_what_the_cuts_touch_from_dates": {"each": dates_part, "all_cut_keys": dict(sorted(totals.items())),
                                                        "trading_days_are": "AAPL's traded days in the lab's first pull"},
              "part_3_the_check": {"rows_that_differ_from_the_saved_panel_with_no_cut": len(check_plain),
                                   "rows_that_differ_from_the_corrected_panel_with_no_cut": len(check_corrected)}}
    if check_plain or check_corrected:
        result["part_3"] = "not made: the check did not hold"
        result["first_differences"] = [list(map(str, item)) for item in (check_plain + check_corrected)[:30]]
        results.write_new(OUT, result, default=str)
        guard.assert_scratch(paths.scratch_db())
        print("STOP: this script does not compute what the two panels hold. Part 3 is not made.")
        return 2

    plain_cut, corrected_cut = scored(False, True), scored(True, True)

    # the 21-day return of a true member's row whose hold contains a cut, from the lab's door, without the cut and with it
    return_rows = []
    for index, frame in panels.items():
        for row in frame.to_dict("records"):
            key, entry = row["key"], row["entry"]
            if key not in cuts or not row["in_D"]:
                continue
            i = bisect_left(trading_days, entry)
            if i + 21 >= len(trading_days) or trading_days[i] != entry:
                continue
            last = trading_days[i + 21]
            if not (broken(stretches_now[key], entry, last) is True and broken(stretches_before[key], entry, last) is False):
                continue
            without = returns.forward_return(stretches_before[key], entry, 21, trading_days, universe=index, purpose="existing_score")
            with_cut = returns.forward_return(stretches_now[key], entry, 21, trading_days, universe=index, purpose="existing_score")
            return_rows.append({"index": index, "key": key, "scored_on": row["date"].isoformat(), "entry": entry.isoformat(),
                                "saved_return_pct": None if pd.isna(row["fwd_21d_total"]) else float(row["fwd_21d_total"]),
                                "lab_return_without_the_cut_pct": without["return_pct"], "lab_return_with_the_cut_pct": with_cut["return_pct"],
                                "with_the_cut": {"gone": with_cut["gone"], "last_trade": str(with_cut["last_trade"]), "why": with_cut["why"]}})
    new_return = {(r["index"], r["key"], r["scored_on"]): r["lab_return_with_the_cut_pct"] for r in return_rows
                  if not together.same(r["lab_return_without_the_cut_pct"], r["lab_return_with_the_cut_pct"])}

    def with_cuts(base: dict, scored_rows: dict) -> tuple[dict, dict]:
        out, tally = {}, {}
        for index, frame in base.items():
            replaced = frame.copy()
            tally[index] = Counter()
            for i, row in enumerate(replaced.to_dict("records")):
                pair = (row["key"], row["date"])
                if pair in scored_rows and any(not together.same(row[c], scored_rows[pair][c]) for c in COMPARED):
                    tally[index]["rows"] += 1
                    tally[index]["members_rows"] += bool(row["in_D"])
                    tally[index]["members_rows_composite_changed"] += bool(row["in_D"]) and not together.same(
                        row["score_corrected"], scored_rows[pair]["score_corrected"])
                    tally[index]["members_rows_momentum_changed"] += bool(row["in_D"]) and not together.same(
                        row["f_momentum"], scored_rows[pair]["f_momentum"])
                    for column in COMPARED:
                        replaced.at[i, column] = scored_rows[pair][column]
                where = (index, row["key"], row["date"].isoformat())
                if where in new_return:
                    tally[index]["members_returns_replaced"] += 1
                    replaced.at[i, "fwd_21d_total"] = float("nan") if new_return[where] is None else new_return[where]
            out[index] = replaced
        return out, {index: dict(found) for index, found in tally.items()}

    saved_cut, tally_plain = with_cuts(panels, plain_cut)
    both_cut, tally_corrected = with_cuts(corrected_panels, corrected_cut)
    on_file = json.loads(ON_FILE.read_text(encoding="utf-8"))
    tables, as_on_file = {}, True
    for index in cover.INDEXES:
        tables[index] = {"saved_panel": first.table(panels[index]), "saved_panel_with_the_cuts": first.table(saved_cut[index]),
                         "every_correction": first.table(corrected_panels[index]), "every_correction_with_the_cuts": first.table(both_cut[index])}
        as_on_file = (as_on_file and tables[index]["saved_panel"] == on_file["indexes"][index]["saved_panel"]
                      and tables[index]["every_correction"] == on_file["indexes"][index]["with_every_correction"])
    result["part_3_the_baselines"] = {
        "cut_keys_with_rows": keys_in_panels, "rows_changed_on_the_saved_panel": tally_plain,
        "rows_changed_on_the_corrected_panel": tally_corrected, "returns_of_holds_that_contain_a_cut": return_rows,
        "the_figures_on_file": {"file": ON_FILE.name, "commit": on_file["run"]["repo_commit"]},
        "the_saved_and_corrected_tables_are_the_ones_on_file": as_on_file, "tables": tables}
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"rows changed by the cuts: on the saved panel {tally_plain}; on the corrected panel {tally_corrected}")
    for item in return_rows:
        print(f"   RETURN {item}")
    for index in cover.INDEXES:
        for name, table in tables[index].items():
            c = table["composite"]
            print(f"   {index} {name:32s} composite {c['mean_ic']:+.4f} (t {c['t']:.2f}, {c['months']} months, bar {c['t_bar']:.2f}) | "
                  f"momentum {table['momentum']['mean_ic']:+.4f} (t {table['momentum']['t']:.2f}) | name-dates {table['name_dates']}")
    if not as_on_file:
        print("STOP: the saved or the corrected table is not the one on file. Say so to the owner.")
        return 2
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
