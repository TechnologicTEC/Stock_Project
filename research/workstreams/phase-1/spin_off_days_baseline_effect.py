"""(d) What DT Midstream's 12 months do to the 2021-26 baseline, beside Phase
0's numbers; and, with it, what the other fixes of 11 Dec 2026 that reach
2021-26 do. (the owner, 10 Dec 2026: "(d) DT Midstream's 12 months against the
2021-26 baseline, beside Phase 0's numbers".) Written and committed before it
is run. NOTHING IS WRITTEN BACK to a Phase 0 file; the figures are reported
BESIDE Phase 0's and not in their place.

THE BASELINE is WS00-F1's, from Phase 0's saved monthly panels as the earlier
measurements read them (earlier_numbers_baseline_effect.table: the
four-factor composite on true members, the corrected market cap, total
return, 21 trading days). The S&P 400 month entered on 2 August 2021 is
dropped as the file is read. ONLY ROWS ENTERED FROM 1 SEPTEMBER 2021 EXIST
HERE. The table of the saved panel must be the one on file
(results/corrections_together_effect.json), or nothing is measured.

PART 1, MOMENTUM: THE ROWS RE-SCORED. A spin-off that no list holds left the
split-adjusted closes without a factor, so the engine's momentum read the
day as a fall. The days: DTE's of 1 July 2021 (DT Midstream; fixed in the
lab on 10 Dec) and the 15 of 2022 to 2026 fixed on 11 Dec
(spin_offs_in_no_list.csv, the rows ruled "spin-off factor" dated from July
2021). THE ROWS: every row of the parent's key in a saved panel that is
scored on or after the day and less than the engine's momentum look-back
(screener.MOMENTUM_LOOKBACK_DAYS calendar days) after it.
  THE CHECK THAT IT COMPUTES WHAT PHASE 0 COMPUTED: those rows are scored by
  Phase 0's own steps (as earlier_numbers_baseline_effect.py scores a row:
  research.lab0.rebuild.score_dates, the WS00-S1 market-cap correction) from
  Phase 0's own inputs, the bars read from the scratch store by a pure read
  (research.lab.loader.stored_bars), and every one is compared with the
  saved row: the status, the two composite scores, the four factor scores
  and the correction factor. If any differs the script STOPS; nothing
  further is measured. A key that is one of Phase 0's past members STOPS it
  too: this script reads a current member's inputs only.
  THE FIX: the same rows scored again with every bar of the key BEFORE the
  day multiplied by the engine's spin-off factor for the day (the factor the
  price door applies; research.lab.prices.spin_off_factors). Nothing else
  about a row changes.
  DT MIDSTREAM'S ROWS ARE GIVEN ON THEIR OWN FIRST, as he ordered, then with
  the 15 days.

PART 2, RETURNS: THE ROWS WHOSE HOLD CONTAINS A DAY (the rule and the code
of dividend_fix_baseline_effect.py). The fully adjusted series changed on 11
Dec on BNY's 122 days of another company's dividend
(dividends_of_another_company.csv) and on the 15 spin-off days. For every
true member's row of such a key whose hold of 21 trading days contains such
a day (the entry day before it, the day on or before the hold's last day, by
the lab's calendar), the 21-day return is read from the lab's returns door
twice, WITHOUT the rows of 11 Dec and WITH them (purpose "existing_score"),
and the saved return is replaced by the door's return with them. "Without"
is the door on the tables as they stood on the morning of 11 Dec: no table
of another company's dividends, the table of spin-offs in no list holding
its first three rows, the first five files of engine's factors. A row whose
saved return is more than 0.05 points from the door's return without them
is LISTED (the two come from two pulls of the adjusted series).

PART 3, THE S&P 400's ROWS UNDER COR AND DOC. In Phase 0's S&P 400 panel
those rows are CoreSite Realty's and Physicians Realty Trust's member
months, scored and returned as Cencora and Healthpeak (found 10 Dec; the two
companies got keys of their own on 11 Dec). They are NOT re-scored as the
right companies here. What is given is the table with those rows LEFT OUT,
so that the size of what they carry is seen.

GIVEN, side by side, for each index: the saved panel (Phase 0's own
numbers); with DT Midstream's rows re-scored; with the 15 days' rows
re-scored too; with the returns of part 2 too; and, for the S&P 400, with
the rows of part 3 left out too. NOT GIVEN: the panel with every correction
and cut of 5 to 8 Dec (its rows are not saved).

Scores and returns are read only for months entered from 1 September 2021.
No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spin_off_days_baseline_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import earlier_numbers_baseline_effect as first  # noqa: E402  (starts on the scratch database; the baseline's own table)

import dataclasses  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
from bisect import bisect_left, bisect_right  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, engine_pin, loader, paths, prices, pull, results, returns  # noqa: E402
from research.lab import whose_dividends  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest, rebuild, sectors, splits  # noqa: E402
from research.lab0 import market_cap as phase0_cap  # noqa: E402

cover = first.cover
HERE = cover.HERE
OUT = HERE / "results" / "spin_off_days_baseline_effect.json"
ON_FILE = HERE / "results" / "corrections_together_effect.json"
HOLD = 21
LISTED_BEYOND = 0.05
FROM = date(2021, 7, 1)
DT_MIDSTREAM = ("DTE", date(2021, 7, 1))
ROWS_BEFORE_TONIGHT = 3                      # VAR, DTE and FTI: the table of spin-offs in no list on the morning of 11 Dec
FILES_BEFORE_TONIGHT = 5                     # the files of engine's factors on the morning of 11 Dec
OTHER_COMPANIES = {"COR": "CoreSite Realty (COR@2021-12-28)", "DOC": "Physicians Realty Trust (DOC@2024-03-01)"}
# THREE NAMES MADE SETTABLE ON 12 DEC 2026, for fixes_to_12_dec_baseline_effect.py, which runs this script's main() after
# the fixes of 12 Dec. Run alone, with these as they are, this script does what it did on 11 Dec.
LABEL_DAYS = "with_the_15_days_rows_re_scored_too"       # the table with every spin-off day's rows re-scored, DT Midstream's among them
COUNT_LABEL_DAYS = "dt_midstream_and_the_15_days"        # the count of those rows
WHAT_THIS_IS = ("the 2021-26 baseline from Phase 0's saved panels, with the rows and returns the fixes of 10 and 11 Dec change "
                "replaced; reported beside Phase 0's numbers and not in their place")
# Keys that are Phase 0's past members and whose rows are therefore NOT re-scored here (this script reads a current
# member's inputs only): their rows whose momentum looks back over a day are LEFT OUT in a last table, and said.
PAST_MEMBERS_NOT_RE_SCORED: tuple = ()
# TWO MORE NAMES MADE SETTABLE ON 28 DEC 2026, for phase_2/baseline_returns_rerun.py, which measures what the days ruled on the returns do. Empty, as they
# are here, they change nothing: the run with the ruled rows taken out shows it, value for value.
MORE_DAYS: dict = {}                         # {key: {day: what the closes before it are multiplied by, or None where only the returns changed}}
MORE_PAST_NOT_RE_SCORED: tuple = ()          # more of Phase 0's past members, treated as those above
MORE_AS_IT_WAS: dict = {}                    # more of the price door's tables as they stood, for the door "without" (part 2's column beside, never a figure)


def same(a, b) -> bool:
    if a is None or (isinstance(a, float) and a != a):
        return b is None or (isinstance(b, float) and b != b)
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return b is not None and b == b and abs(float(a) - float(b)) <= 1e-9


def scored(names: dict, wanted: dict) -> dict:
    """{(key, date): the panel's columns} by Phase 0's own steps, as earlier_numbers_baseline_effect.py's `scored`."""
    lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    dates = sorted({d for days in wanted.values() for d in days})
    factor_for = {}
    for key, name in names.items():
        days = list(name.prices.index)
        closes = first.raw_and_split(key)
        raw = closes[0] if closes else None
        events = splits.split_events(*closes) if closes else []
        for p in wanted[key]:
            i = bisect_right(days, p)
            day = days[i - 1] if i and days[i - 1] >= p - lookback else None
            got = phase0_cap.correction(
                name.pit.get("shares", []), p, events,
                raw_close=float(raw[day]) if day and raw is not None and day in raw.index and raw[day] == raw[day] else None,
                engine_close=float(name.prices["close"].iloc[i - 1]) if day else None) if day else None
            if got and abs(got["k"] - 1.0) >= first.SAME:
                factor_for[(key, p)] = got["k"]
    engine_rows, _ = rebuild.score_dates(names, dates)
    corrected_rows, _ = rebuild.score_dates(names, dates, adjust=lambda key, as_of, m: phase0_cap.scale(m, factor_for.get((key, as_of), 1.0)))
    engine = rebuild.to_frame(engine_rows)
    corrected = rebuild.to_frame(corrected_rows)[["key", "date", "score", "f_valuation"]].rename(
        columns={"score": "score_corrected", "f_valuation": "f_valuation_corrected"})
    out = {}
    for row in engine.merge(corrected, on=["key", "date"], how="left").to_dict("records"):
        if row["date"] in wanted[row["key"]]:
            row["k"] = factor_for.get((row["key"], row["date"]), 1.0)
            out[(row["key"], row["date"])] = {c: row[c] for c in first.COMPARED}
    return out


def main() -> int:
    files = prices.default_files()
    today, _ = cover.company_numbers()
    past = {row["key"] for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", first.SNAPSHOT)), "api_cache.profile")
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    days = calendar.covered(all_days, last_price_day=prices.last_price_day(files))

    panels = {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)          # the lock: nothing earlier is kept
    on_file = json.loads(ON_FILE.read_text(encoding="utf-8"))
    saved_tables = {index: first.table(panels[index]) for index in cover.INDEXES}
    if any(saved_tables[index] != on_file["indexes"][index]["saved_panel"] for index in cover.INDEXES):
        print("STOP: the table of the saved panel is not the one on file. Nothing is measured.")
        return 2

    # ---- part 1: the days, and the rows whose momentum looks back over one
    no_list = prices.read_no_list(files.no_list)
    engine = prices.spin_off_factors(files.spin_off_factors)
    spin_days = {key: sorted(row["day"] for row in rows if row["price_series"] == "spin-off factor" and row["day"] >= FROM)
                 for key, rows in no_list.items()}
    spin_days = {key: found for key, found in spin_days.items() if found}
    for key, more in MORE_DAYS.items():
        added = {day for day, scale in more.items() if scale is not None}
        if added:
            spin_days[key] = sorted(added | set(spin_days.get(key, [])))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    wanted: dict[str, set] = {}
    for frame in panels.values():
        for row in frame[frame["key"].isin(spin_days)][["key", "date"]].drop_duplicates().itertuples():
            if any(day <= row.date < day + look_back for day in spin_days[row.key]):
                wanted.setdefault(row.key, set()).add(row.date)
    not_re_scored = {key: sorted(wanted.pop(key)) for key in list(wanted) if key in (*PAST_MEMBERS_NOT_RE_SCORED, *MORE_PAST_NOT_RE_SCORED)}
    in_the_past = sorted(key for key in wanted if key in past)
    if in_the_past:
        print(f"STOP: {in_the_past} are Phase 0's past members; this script reads a current member's inputs only. Nothing is measured.")
        return 2

    def name_data(key: str, scaled_before: list) -> rebuild.NameData:
        cik = today[key]
        facts = paths.raw("edgar", "companyfacts") / f"CIK{cik}.json.gz"
        if not facts.is_file():
            facts = paths.must_exist(paths.raw("edgar_phase1", "companyfacts") / f"CIK{cik}.json.gz")
        bars = loader.stored_bars(key, first.PRICES_FROM, first.PRICES_TO)
        if bars is None or bars.empty:
            raise RuntimeError(f"{key}: no bars in the scratch store")
        bars = bars.copy()
        for day in scaled_before:
            before, more = [d < day for d in bars.index], MORE_DAYS.get(key, {}).get(day)
            scale = engine[key][day] if more is None else more
            for column in ("open", "high", "low", "close"):
                if column in bars.columns:
                    bars.loc[before, column] = bars.loc[before, column].astype(float) * scale
        return rebuild.NameData(key=key, ticker=key, pit=edgar_raw.pit_from_file(facts), prices=bars,
                                profile=sectors.profile_inputs([key], profile_rows).get(key))

    saved_rows = {}
    for frame in panels.values():
        for row in frame[frame["key"].isin(wanted)].to_dict("records"):
            if row["date"] in wanted[row["key"]]:
                saved_rows[(row["key"], row["date"])] = row
    as_held = scored({key: name_data(key, []) for key in wanted}, wanted)
    differ = [(key, str(day), column, saved_rows[(key, day)][column], got[column])
              for (key, day), got in sorted(as_held.items()) for column in first.COMPARED
              if not same(saved_rows[(key, day)][column], got[column])]
    print(f"part 1: {len(wanted)} keys, {len(saved_rows)} name-dates whose momentum looks back over a day | THE CHECK: {len(as_held)} rows scored "
          f"from Phase 0's inputs, {len(as_held) * len(first.COMPARED)} values; that differ from the saved panel: {len(differ)}")
    if differ:
        for item in differ[:25]:
            print("   DIFFERS", item)
        print("STOP: this script does not compute what Phase 0 computed. Nothing further is measured.")
        return 2
    as_fixed = scored({key: name_data(key, spin_days[key]) for key in wanted}, wanted)

    def with_rows(frame: pd.DataFrame, keys: set) -> tuple[pd.DataFrame, dict]:
        fixed = frame.copy()
        counts = {"rows": 0, "true_member_rows": 0, "momentum_changed": 0, "composite_changed": 0}
        for i, row in enumerate(fixed.to_dict("records")):
            got = as_fixed.get((row["key"], row["date"])) if row["key"] in keys else None
            if got is None:
                continue
            counts["rows"] += 1
            counts["true_member_rows"] += bool(row["in_D"])
            counts["momentum_changed"] += not same(row["f_momentum"], got["f_momentum"])
            counts["composite_changed"] += not same(row["score_corrected"], got["score_corrected"])
            for column in first.COMPARED:
                fixed.at[i, column] = got[column]
        return fixed, counts

    # ---- part 2: the returns
    with tempfile.TemporaryDirectory() as folder:
        as_it_was = Path(folder) / "spin_offs_in_no_list.csv"
        lines = files.no_list.read_text(encoding="utf-8").splitlines()
        as_it_was.write_text("\n".join(lines[:1 + ROWS_BEFORE_TONIGHT]) + "\n", encoding="utf-8", newline="\n")
        without = dataclasses.replace(files, dividends_of_others=None, no_list=as_it_was,
                                      spin_off_factors=tuple(files.spin_off_factors)[:FILES_BEFORE_TONIGHT], **MORE_AS_IT_WAS)
        changed_days = {key: [day for day in found if day != DT_MIDSTREAM[1] or key != DT_MIDSTREAM[0]] for key, found in spin_days.items()}
        for key, rows in whose_dividends.read_table(files.dividends_of_others).items():
            changed_days.setdefault(key, []).extend(row["day"] for row in rows)
        for key, more in MORE_DAYS.items():
            changed_days.setdefault(key, []).extend(day for day in more if day not in changed_days[key])
        changed_days = {key: sorted(found) for key, found in changed_days.items() if found}
        stretches: dict[tuple, list] = {}

        def door(key: str, which: str) -> list:
            if (key, which) not in stretches:
                stretches[(key, which)] = prices.stretches_for(key, files if which == "with" else without)
            return stretches[(key, which)]

        return_rows, new_returns, not_on_the_calendar = [], {}, 0
        for index, frame in panels.items():
            for i, row in enumerate(frame.to_dict("records")):
                key, entry = row["key"], row["entry"]
                if not row["in_D"] or key not in changed_days:
                    continue
                at = bisect_left(days, entry)
                if at + HOLD >= len(days) or days[at] != entry:
                    not_on_the_calendar += 1
                    continue
                inside = [day for day in changed_days[key] if entry < day <= days[at + HOLD]]
                if not inside:
                    continue
                before = returns.forward_return(door(key, "without"), entry, HOLD, days, universe=index, purpose="existing_score")
                after = returns.forward_return(door(key, "with"), entry, HOLD, days, universe=index, purpose="existing_score")
                saved = None if pd.isna(row["fwd_21d_total"]) else float(row["fwd_21d_total"])
                item = {"index": index, "key": key, "scored_on": row["date"].isoformat(), "entry": entry.isoformat(),
                        "days_in_the_hold": [day.isoformat() for day in inside], "scored": row["status"] == rebuild.SCORED,
                        "saved_return_pct": saved, "door_return_without_pct": before["return_pct"], "door_return_with_pct": after["return_pct"]}
                item["saved_and_door_differ_by_more_than_0_05_points"] = bool(
                    saved is None or before["return_pct"] is None or abs(saved - before["return_pct"]) > LISTED_BEYOND)
                return_rows.append(item)
                if after["return_pct"] is not None:
                    new_returns[(index, i)] = after["return_pct"]

    # ---- the tables, side by side
    tables, counts = {}, {}
    for index, frame in panels.items():
        dtm, counts_dtm = with_rows(frame, {DT_MIDSTREAM[0]})
        fifteen, counts_all = with_rows(frame, set(wanted))
        with_returns = fifteen.copy()
        for (which, i), value in new_returns.items():
            if which == index:
                with_returns.at[i, "fwd_21d_total"] = value
        tables[index] = {"saved_panel": saved_tables[index], "with_dt_midstreams_rows_re_scored": first.table(dtm),
                         LABEL_DAYS: first.table(fifteen), "with_the_returns_too": first.table(with_returns)}
        counts[index] = {"dt_midstream": counts_dtm, COUNT_LABEL_DAYS: counts_all,
                         "returns_replaced": sum(which == index for which, _ in new_returns)}
        if index == "sp400":
            others = with_returns["key"].isin(OTHER_COMPANIES)
            counts[index]["rows_of_another_company_left_out"] = {key: {"rows": int((with_returns["key"] == key).sum()),
                                                                       "true_member_rows": int(((with_returns["key"] == key) & with_returns["in_D"]).sum())}
                                                                 for key in OTHER_COMPANIES}
            tables[index]["with_the_rows_under_cor_and_doc_left_out_too"] = first.table(with_returns[~others].reset_index(drop=True))
            with_returns = with_returns[~others].reset_index(drop=True)
        if not_re_scored:                        # a past member's rows whose momentum looks back over a day: left out, not re-scored
            mine = pd.Series([row.key in not_re_scored and row.date in not_re_scored[row.key] for row in with_returns.itertuples()],
                             index=with_returns.index, dtype=bool)
            counts[index]["rows_of_a_past_member_not_re_scored_and_left_out"] = {
                key: {"rows": int(((with_returns["key"] == key) & mine).sum()),
                      "true_member_rows": int(((with_returns["key"] == key) & mine & with_returns["in_D"]).sum())} for key in not_re_scored}
            if mine.any():
                tables[index]["with_a_past_members_rows_that_were_not_re_scored_left_out_too"] = first.table(with_returns[~mine].reset_index(drop=True))

    momentum_rows = [{"key": key, "scored_on": day.isoformat(), "f_momentum_saved": saved_rows[(key, day)]["f_momentum"],
                      "f_momentum_fixed": got["f_momentum"], "score_corrected_saved": saved_rows[(key, day)]["score_corrected"],
                      "score_corrected_fixed": got["score_corrected"], "true_member": bool(saved_rows[(key, day)]["in_D"])}
                     for (key, day), got in sorted(as_fixed.items())]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": WHAT_THIS_IS,
           "the_saved_tables_are_the_ones_on_file": True, "phase0_reported": first.PHASE0_REPORTED,
           "past_members_not_re_scored": {key: [day.isoformat() for day in found] for key, found in not_re_scored.items()},
           "part_1": {"days": {key: [day.isoformat() for day in found] for key, found in sorted(spin_days.items())},
                      "keys_with_a_row": sorted(wanted), "name_dates": len(saved_rows),
                      "the_check_values_that_differ_from_the_saved_panel": len(differ), "each": momentum_rows},
           "part_2": {"keys": sorted(changed_days), "rows_entered_on_a_day_off_the_labs_calendar": not_on_the_calendar,
                      "true_member_rows_whose_hold_contains_a_day": {index: sum(row["index"] == index for row in return_rows) for index in cover.INDEXES},
                      "listed_saved_and_door_differ": [(row["index"], row["key"], row["entry"]) for row in return_rows
                                                       if row["saved_and_door_differ_by_more_than_0_05_points"]],
                      "each": return_rows},
           "part_3": {"keys": OTHER_COMPANIES}, "rows_changed": counts, "tables": tables}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    dtm_rows = [row for row in momentum_rows if row["key"] == DT_MIDSTREAM[0]]
    print(f"DT Midstream's rows: {len(dtm_rows)}, from {dtm_rows[0]['scored_on'] if dtm_rows else None} to {dtm_rows[-1]['scored_on'] if dtm_rows else None}")
    print(f"part 2: rows whose hold contains a day {out['part_2']['true_member_rows_whose_hold_contains_a_day']}, listed "
          f"{len(out['part_2']['listed_saved_and_door_differ'])} | rows changed {counts}")
    for index in cover.INDEXES:
        for name, table in tables[index].items():
            c = table["composite"]
            print(f"   {index} {name:45s} composite {c['mean_ic']:+.4f} (t {c['t']:.2f}, {c['months']} months, bar {c['t_bar']:.2f}) | "
                  + " | ".join(f"{factor} {table[factor]['mean_ic']:+.4f} (t {table[factor]['t']:.2f})" for factor in first.FACTORS)
                  + f" | name-dates {table['name_dates']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
