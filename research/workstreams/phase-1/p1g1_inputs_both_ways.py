"""Do Gate 2b's inputs hold bars from before production's first stored day
for Q, SKYD and CR, and what does the reproduction give both ways? (the owner, 8
Dec 2026: "P1-G1 runs on the inputs Phase 0's Gate 2b used, since they
reproduced the stored validation. Check whether those inputs hold bars for Q
and SKYD before 3 November and 7 August 2025, and for CR before 22 September
2025. If they do, Decision B's trim may not match what the job got: bring me
that and the figures both ways before building.") Written and committed
before it is run.

SEEN BEFORE THIS WAS WRITTEN, and said so. On the morning of 8 Dec the scratch
store was counted for the four tickers (days and counts, no close): Q 270
bars from 3 November 2025; SKYD 331 from 7 August 2025; SW 1,520 and CR 1,520
from 10 November 2020. And the shape of Gate 2b's saved S&P 400 panel was
read (24,400 rows, 23,898 with a return; CR 61 rows, all scored). No figure
of the trimmed way has been seen: none has been computed.

GATE 2B'S INPUTS are the bars the engine's own code fetched from Alpaca into
the scratch database for Phase 0 on 2 December 2026 (source "alpaca"),
Phase 0's saved SEC facts files and its copy of production's sector
profiles. They are read from the store
(engine.cache.get_price_history(ticker, "alpaca", ...)); nothing here can
fetch, and the whole run is inside research.lab.pull.no_network().

"THE TRIM" is Decision B's rule with CR added, as it stood on the morning of
8 Dec: no bar of a ticker is handed over from before production's first
stored day for it (results/prod_bars_read.json: Q 3 November 2025, SKYD 7
August 2025, CR 22 September 2025, SW 28 July 2020).

PART A. DAYS AND COUNTS, for Q, SKYD, CR and SW: the bars Gate 2b's inputs
hold (how many, the first day, the last day, when the rows were written);
how many are dated before production's first stored day; and how many of
those lie inside the span the reproduction reads for the ticker's index
(from 260 days before the stored window's start to 91 days after its end).
No close is read.

PART B. THE FIGURES BOTH WAYS, one index at a time.
  WHERE THE TRIM DROPS NO BAR inside the span for any ticker of the index,
  the two ways are the same run. That is said, with the count, and the
  figure is Gate 2b's own on file. Nothing is scored.
  WHERE IT DROPS BARS:
  1. THE TIE. Gate 2b's saved panel (research/data/panels/phase0/
     <index>_R.parquet: every name on every date, its score and its 91-day
     price-only return) is read, and the composite's mean IC and t are made
     from it with the engine's own per-date ICs and Gate 2b's own formula
     (ws-00/gate2b_fresh_rebuild.py, `unrounded`: the mean of the per-date
     ICs; t = mean / (sd / sqrt(eff)), eff = dates x 30 / 91). They must be
     the figures in ws-00/results/gate2b_<index>.json ("fresh": the mean IC,
     the t, the dates, the points) to 1e-9. If not: STOP, nothing further.
  2. THE CHECK. Each ticker the trim touches is scored again on the panel's
     dates from Gate 2b's inputs AS THEY ARE, alone, by Phase 0's rebuild
     loop and the engine's own forward return. Every row must be the saved
     panel's row: the status, the score, the recommendation, every factor
     score, and the return to two decimals. If not: STOP. (The engine scores
     on fixed curves, so a name scored alone is the name scored in the
     batch; this shows it for the names in question.)
  3. THE TRIMMED WAY. The same ticker scored again with its bars from before
     production's first stored day left out. Its rows and its returns take
     the place of the saved ones, and the mean IC and t are made again the
     same way.
  Given side by side: Gate 2b's inputs as they are; trimmed; the stored
  figure; and the registered tolerance (mean IC within 0.005, t within 0.30).
  And for each touched ticker, both ways: on how many dates it is scored and
  on how many it has a point (a score and a return).

THE LOCK. The S&P 400's stored window starts on 28 July 2021. Reproducing the
stored S&P 400 result on its own window is the one exception the lock has
(research.lab.locks, purpose "reproduce_stored"), and every date is put to
the lock before a return of it is read or made. Nothing else dated before 1
September 2021 is touched. WS00-H2016 is not touched. No Phase 0 file is
changed.

THIS IS NOT P1-G1. P1-G1 is run once, as registered, through the lab, after
the loader's third source is built. These are Gate 2b's own figures and one
changed name, for the owner's ruling on what that source hands over.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g1_inputs_both_ways.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"       # the source is named; only stored bars are read

import json  # noqa: E402
import sqlite3  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import cache, universe  # noqa: E402
from engine import screener_validation as validation  # noqa: E402
from research.lab import engine_pin, locks  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, rebuild  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g1_inputs_both_ways.json"
PROD_READ = HERE / "results" / "prod_bars_read.json"
GATE_2B = HERE.parent / "ws-00" / "results"
SNAPSHOT = "2026-12-02"
TICKERS = ("Q", "SKYD", "CR", "SW")
TRIMMED = ("Q", "SKYD", "CR")                        # Decision B's two, and CR as his word of the morning had it
INDEXES = ("sp500", "sp400")
STEP, HORIZON = 30, 91                               # ws-00/gate1_loop_equality.py
WARMUP = validation._PRICE_WARMUP_DAYS
TOLERANCE = {"mean_ic": 0.005, "t_stat": 0.30}       # registry phase-1.yaml, P1-G1 (the WS00-G2 rule)
EMPTY = ["open", "high", "low", "close", "volume"]


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def same(a, b) -> bool:
    blank_a = a is None or (isinstance(a, float) and a != a)
    blank_b = b is None or (isinstance(b, float) and b != b)
    if blank_a or blank_b:
        return blank_a and blank_b
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= 1e-9


def stored_bars(ticker: str, lo: date, hi: date) -> pd.DataFrame:
    """The bars the store holds for a ticker in [lo, hi], as the engine's get_history_df lays them out.
    A pure read of the store: no ensure_cached, so nothing can be fetched."""
    rows = cache.get_price_history(ticker, "alpaca", lo, hi)
    if not rows:
        return pd.DataFrame(columns=EMPTY)
    return pd.DataFrame(rows).set_index("date").sort_index()


def unrounded(points: list[dict]) -> dict:
    """Gate 2b's own figure for the composite (ws-00/gate2b_fresh_rebuild.py, `unrounded`)."""
    ics = pd.Series(validation.per_date_ics(points, factor=None))
    eff = max(1.0, len(ics) * min(STEP / HORIZON, 1.0))
    sd = float(ics.std(ddof=1))
    return {"mean_ic": float(ics.mean()), "t_stat": float(ics.mean() / (sd / eff ** 0.5)), "n_dates": int(len(ics)),
            "n_dates_eff": eff, "n_points": len(points)}


def points_of(frame: pd.DataFrame) -> list[dict]:
    """The points Gate 2b summarised: every scored row that has a return."""
    out = []
    for row in frame.to_dict("records"):
        if row["status"] == rebuild.SCORED and not pd.isna(row["fwd_91d_price"]):
            out.append({"date": row["date"], "ticker": row["ticker"], "score": float(row["score"]),
                        "recommendation": row["recommendation"], "forward_return_pct": float(row["fwd_91d_price"]), "factors": {}})
    return out


def scored_alone(ticker: str, dates: list[date], bars: pd.DataFrame, ciks: dict, profile_rows: list, index: str) -> pd.DataFrame:
    """One ticker on the panel's dates from the bars given, by Phase 0's loop and the engine's forward return:
    the panel's own columns."""
    names, report = load.current_names([ticker], dates[0], dates[-1], cik_by_ticker=ciks, profile_rows=profile_rows,
                                       edgar_folder=paths.raw("edgar", "companyfacts"), load_prices=lambda _t, _lo, _hi: bars)
    problems = {key: value for key, value in report.items() if key in ("no_cik", "facts_error", "price_error", "no_profile") and value}
    if problems or ticker not in names:
        raise SystemExit(f"STOP: {ticker} could not be loaded as Gate 2b loaded it: {problems}")
    names[ticker].prices = bars                       # an empty frame stays the name's bars: nothing is fetched for it
    rows, _ = rebuild.score_dates(names, dates)
    frame = rebuild.to_frame(rows)
    returns = []
    for row in rows:
        locks.check_entry(row["date"], universe=index, purpose="reproduce_stored")
        fwd = validation.forward_return_pct(ticker, row["date"], HORIZON, bars) if row["status"] == rebuild.SCORED else None
        returns.append(None if fwd is None else round(fwd, 2))
    frame["fwd_91d_price"] = returns
    return frame


def main() -> int:
    production = json.loads(PROD_READ.read_text(encoding="utf-8"))
    first_stored = {ticker: date.fromisoformat(production["each"][ticker]["by_source"]["alpaca"]["first_day"]) for ticker in TICKERS}
    gate = {index: json.loads((GATE_2B / f"gate2b_{index}.json").read_text(encoding="utf-8")) for index in INDEXES}
    spans = {}
    for index in INDEXES:
        start, end = (date.fromisoformat(day) for day in gate[index]["window"])
        spans[index] = (start - timedelta(days=WARMUP), end + timedelta(days=HORIZON))
    index_of = {ticker: next((index for index in INDEXES if ticker in universe.tickers(index)), None) for ticker in TICKERS}

    # ---- PART A: days and counts -------------------------------------------------------------------------
    con = sqlite3.connect(f"file:{paths.scratch_db().resolve().as_posix()}?mode=ro", uri=True)
    try:
        part_a = {}
        for ticker in TICKERS:
            days = [the_day(row[0]) for row in con.execute(
                "select date from price_cache where ticker = ? and source = 'alpaca' order by date", (ticker,))]
            written = con.execute("select min(fetched_at), max(fetched_at) from price_cache where ticker = ? and source = 'alpaca'",
                                  (ticker,)).fetchone()
            lo, hi = spans[index_of[ticker]]
            before = [day for day in days if day < first_stored[ticker]]
            part_a[ticker] = {
                "index": index_of[ticker], "gate_2b_inputs": {"bars": len(days), "first_day": days[0].isoformat(), "last_day": days[-1].isoformat(),
                                                              "rows_written_utc": [str(written[0])[:19], str(written[1])[:19]]},
                "productions_first_stored_day": first_stored[ticker].isoformat(),
                "bars_before_productions_first_stored_day": len(before),
                "of_them_inside_the_span_the_reproduction_reads": sum(lo <= day <= hi for day in before),
                "the_span": [lo.isoformat(), hi.isoformat()], "the_trim_names_it": ticker in TRIMMED}
            print(f"PART A. {ticker:5s} ({index_of[ticker]}): Gate 2b's inputs hold {len(days)} bars, {days[0]} to {days[-1]} | production's first "
                  f"stored day {first_stored[ticker]} | bars before it {len(before)}, inside the span "
                  f"{part_a[ticker]['of_them_inside_the_span_the_reproduction_reads']}", flush=True)
    finally:
        con.close()

    # ---- PART B: the figures both ways -----------------------------------------------------------------------
    ciks = edgar_raw.ticker_map(json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8")))
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT)), "api_cache.profile")
    part_b, stop = {}, None
    for index in INDEXES:
        fresh, stored = gate[index]["fresh"], gate[index]["stored"]["overall"]
        touched = [ticker for ticker in TRIMMED if index_of[ticker] == index and part_a[ticker]["of_them_inside_the_span_the_reproduction_reads"]]
        named = [ticker for ticker in TRIMMED if index_of[ticker] == index]
        out = {"tickers_the_trim_names": named, "tickers_it_drops_a_bar_of": touched,
               "stored": {"mean_ic": stored["mean_ic"], "t_stat": stored["t_stat"]}, "tolerance": TOLERANCE,
               "gate_2b_on_file": {key: fresh[key] for key in ("mean_ic", "t_stat", "n_dates")} | {"n_points": gate[index]["n_points"]}}
        part_b[index] = out
        if not touched:
            out["both_ways"] = "the same run: the trim drops no bar of any ticker of this index inside the span, so nothing is scored again"
            print(f"PART B. {index}: the trim names {named} and drops no bar inside the span: both ways are Gate 2b's own figure, "
                  f"mean IC {fresh['mean_ic']:+.4f}, t {fresh['t_stat']:.2f} (stored {stored['mean_ic']:+.3f}, t {stored['t_stat']:.2f})", flush=True)
            continue

        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"{index}_R.parquet")))
        panel["date"] = panel["date"].map(the_day)
        dates = sorted(set(panel["date"]))
        for day in dates:
            locks.check_entry(day, universe=index, purpose="reproduce_stored")        # before any return of the day is read
        as_they_are = unrounded(points_of(panel))
        tie = all(abs(as_they_are[key] - out["gate_2b_on_file"][key]) <= 1e-9 for key in ("mean_ic", "t_stat")) and (
            as_they_are["n_dates"], as_they_are["n_points"]) == (out["gate_2b_on_file"]["n_dates"], out["gate_2b_on_file"]["n_points"])
        out["the_tie"] = {"from_the_saved_panel": as_they_are, "is_gate_2bs_figure_on_file": tie}
        print(f"PART B. {index}: THE TIE: from the saved panel mean IC {as_they_are['mean_ic']:.10f}, t {as_they_are['t_stat']:.10f}, "
              f"{as_they_are['n_dates']} dates, {as_they_are['n_points']} points -> {'holds' if tie else 'DOES NOT HOLD'}", flush=True)
        if not tie:
            stop = f"{index}: the saved panel does not give Gate 2b's figure on file"
            break

        lo, hi = spans[index]
        compared = ["status", "score", "recommendation"] + [column for column in panel.columns if column.startswith("f_")] + ["fwd_91d_price"]
        trimmed_panel, each = panel.copy(), {}
        for ticker in touched:
            bars = stored_bars(ticker, lo, hi)
            saved = panel[panel["key"] == ticker].sort_values("date").reset_index(drop=True)
            again = scored_alone(ticker, dates, bars, ciks, profile_rows, index)
            differing = [(row_saved["date"].isoformat(), column) for row_saved, row_again in zip(saved.to_dict("records"), again.to_dict("records"))
                         for column in compared if not same(row_saved[column], row_again.get(column))]
            check = len(saved) == len(again) == len(dates) and not differing
            cut = bars[[day >= first_stored[ticker] for day in bars.index]]
            trimmed = scored_alone(ticker, dates, cut, ciks, profile_rows, index)
            each[ticker] = {
                "bars_as_they_are": int(len(bars)), "bars_trimmed": int(len(cut)),
                "the_check_scored_alone_it_is_the_saved_panels_rows": check, "first_differences": differing[:20],
                "as_they_are": {"dates_scored": int((again["status"] == rebuild.SCORED).sum()), "points": int(again["fwd_91d_price"].notna().sum())},
                "trimmed": {"dates_scored": int((trimmed["status"] == rebuild.SCORED).sum()), "points": int(trimmed["fwd_91d_price"].notna().sum()),
                            "statuses": trimmed["status"].value_counts().to_dict(),
                            "first_date_with_a_point": min((day.isoformat() for day, value in zip(trimmed["date"], trimmed["fwd_91d_price"])
                                                            if not pd.isna(value)), default=None)}}
            print(f"PART B. {index}: {ticker}: bars {len(bars)} as they are, {len(cut)} trimmed | THE CHECK (scored alone it is the saved panel's "
                  f"rows): {'holds' if check else 'DOES NOT HOLD ' + str(differing[:5])} | points {each[ticker]['as_they_are']['points']} as they "
                  f"are, {each[ticker]['trimmed']['points']} trimmed", flush=True)
            if not check:
                stop = f"{index}: {ticker} scored alone is not the saved panel's rows"
                break
            where = trimmed_panel.index[trimmed_panel["key"] == ticker]
            by_date = trimmed.set_index("date")
            for i in where:
                row = by_date.loc[trimmed_panel.at[i, "date"]]
                for column in ("status", "score", "recommendation", "fwd_91d_price"):
                    trimmed_panel.at[i, column] = row[column]
        out["each_ticker"] = each
        if stop:
            break
        the_trimmed_way = unrounded(points_of(trimmed_panel))
        out["both_ways"] = {"gate_2bs_inputs_as_they_are": as_they_are, "trimmed": the_trimmed_way,
                            "difference_trimmed_less_as_they_are": {key: the_trimmed_way[key] - as_they_are[key] for key in ("mean_ic", "t_stat")},
                            "against_the_stored_figure": {
                                way: {"mean_ic": got["mean_ic"] - stored["mean_ic"], "t_stat": got["t_stat"] - stored["t_stat"],
                                      "inside_the_tolerance": abs(got["mean_ic"] - stored["mean_ic"]) <= TOLERANCE["mean_ic"]
                                      and abs(got["t_stat"] - stored["t_stat"]) <= TOLERANCE["t_stat"]}
                                for way, got in (("as_they_are", as_they_are), ("trimmed", the_trimmed_way))}}
        print(f"PART B. {index}: AS THEY ARE mean IC {as_they_are['mean_ic']:+.6f}, t {as_they_are['t_stat']:.4f}, {as_they_are['n_points']} points | "
              f"TRIMMED mean IC {the_trimmed_way['mean_ic']:+.6f}, t {the_trimmed_way['t_stat']:.4f}, {the_trimmed_way['n_points']} points | "
              f"stored {stored['mean_ic']:+.3f}, t {stored['t_stat']:.2f} | inside the tolerance: "
              f"{out['both_ways']['against_the_stored_figure']['as_they_are']['inside_the_tolerance']} and "
              f"{out['both_ways']['against_the_stored_figure']['trimmed']['inside_the_tolerance']}", flush=True)

    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "what_this_is": "Gate 2b's inputs for the four tickers of decision B, and Gate 2b's own figures with and without the trim; not P1-G1",
              "productions_first_stored_days_are_from": {"file": PROD_READ.name, "read_at_utc": production["read_at_utc"]},
              "part_a_days_and_counts": part_a, "part_b_the_figures_both_ways": part_b, "stopped": stop}
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(("STOP: " + stop + ". " if stop else "") + f"wrote {OUT.name}")
    return 2 if stop else 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
