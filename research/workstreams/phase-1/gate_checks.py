"""The lab's own gate checks, P1-G1 to P1-G7, run exactly as registered
(research/registry/phase-1.yaml; plan Step 3). Written and committed before
it is run. No registered check, tolerance, threshold, seed or range is changed
here. What follows is HOW EACH IS READ where the registered words leave
something to be made exact, and every reading was written before any figure
of this run was seen.

SEEN BEFORE THIS WAS WRITTEN, and said. Gate 2b's own figures on file (S&P 500
+0.0499, t 2.05; S&P 400 +0.014838, t 0.7319) and its saved panels' shapes;
Phase 0's baseline from its saved panels, made with Phase 0's own functions on
5 Dec (+0.0274, t 1.80; +0.0200, t 1.47 on 59 months); the harness's tests on
made-up numbers. NOT SEEN: any figure made by the lab's own statistics on real
data, any random feature drawn from the registered seed, any planted feature
on real data, any harness report on real data.

FOR ALL SEVEN
- Each gate is run whatever the others give, and every result is written. An
  error inside a gate is written as "did not run" with the error: that is not
  a pass.
- The run must be on the pinned engine (research.lab.engine_pin.require_pin).
- No call of any kind: the whole run is inside research.lab.pull.no_network().
- One result file, results/gate_checks.json, never written over. The planted
  feature's own harness report is saved beside it (results/
  p1g3_planted_lookahead_sp500.json and .md): the first harness report on
  real data.
- A pass is the registered `pass_if` and nothing else. What is "said beside"
  a gate has no pass mark.

P1-G1, the stored monthly validation. On Gate 2b's inputs as they are (the owner,
8 Dec 2026): research.lab.loader.Platform over the bars the scratch store
holds under "alpaca" (loader.stored_bars, which cannot fetch) for each index's
span, 260 days before its stored window to 91 days after it and never past
today; SEC's saved ticker list for the company numbers; Phase 0's facts files
(raw/edgar/companyfacts); Phase 0's copy of production's sector profiles. The
dates are the job's: every 30 days from the window's first day, none later
than its last day or than 91 days before today. Each date is scored by
research.lab.features.existing.score_names with the engine's market cap; a
name with no sector profile is left out and counted. The return is
research.lab.returns.stored_validation_return at 91 calendar days, rounded to
two decimals as the job rounds, and the lock is asked there for every date
(purpose "reproduce_stored"). The statistic is the lab's
(research.lab.stats): the mean of the per-date rank ICs over the dates with
20 names or more; t = mean / (sd / sqrt(eff)), eff = dates x 30 / 91.
  PASS, as registered: the mean IC within 0.005 and the t within 0.30 of
  +0.050, t 2.05 (S&P 500) and +0.015, t 0.72 (S&P 400), for both. The two
  stored pairs are read from the registry's words and checked against Phase
  0's copy of the stored result.
  SAID BESIDE IT: the names with no profile, no company number, no facts file
  and no bars, against the lists Gate 2b counted (if they differ it is said
  first); every row against Gate 2b's saved panel (status, score, the four
  factor scores, the return); the engine's own per-date ICs on the same
  points; Gate 2b's own figure.

P1-G2, the Phase 0 baseline. From Phase 0's saved monthly panels. Rows entered
before 1 September 2021 are dropped as the file is read (the S&P 400's one
locked month), and the lock is asked for every entry day (purpose
"existing_score") before a return is read. The points are Phase 0's (true
members, scored, with a 21-trading-day total return); the value is the
composite on the corrected market cap; the statistic is the lab's (step 21,
hold 21).
  PASS, as registered with the addition of 5 Dec: the mean IC rounded to four
  places and the t to two are +0.0274 and 1.80 on 60 months (S&P 500) and
  +0.0200 and 1.47 on 59 months (S&P 400).

P1-G3, the planted lookahead. S&P 500, the lab's own membership, the
validation months (November 2021 to May 2024), purpose "new_feature". The
planted feature (research.lab.calibration.planted) is each member's
21-trading-day total return over the month that FOLLOWS, from the lab's one
door, plus normal noise whose spread is THREE TIMES that month's own spread of
returns across names, from the seed 20261208 (not the calibration's seed,
which is drawn from once). Three times, because "mixed with noise" should
mean more noise than signal; it was fixed before any figure was seen, and
with it a rank IC near 0.3 is expected at 21 days. It goes through
research.lab.harness.evaluate at 21, 63, 126 and 252 trading days.
  PASS, as registered: the alarm trips (a mean rank IC of 0.10 or more,
  either sign, at any hold). Also required of the report, as the registered
  threshold says: it is stamped "suspect: treat as a bug until explained" and
  may not be recorded as tested.

P1-G4, no reading past the as-of date. Two halves, both must hold.
  (i) "A feature is handed only rows dated at or before its as-of date." For
  every validation month and every S&P 500 member, the lab's own source
  (research.lab.loader.Lab: the lab's price files through the door, the
  corrected company numbers, the filings) hands the name over through a
  feature's view. Counted here, apart from the loader's own check: the newest
  bar, the newest filing day of any fact and the newest split handed, each
  against the day. PASS: none is later. A name the lab cannot hand over at
  all is counted and named; it is handed nothing.
  (ii) "A feature that asks for a later row is put through the harness."
  Three features, each asking its view for something dated after its day: a
  name as of a later scoring day; the view of a later day; a table's rows up
  to a later day. Each through research.lab.harness.evaluate. PASS: each
  stops the run with Lookahead, an error and not a value.

P1-G5, the lockbox. (i) The returns door is asked for a 21-trading-day return
entered on the entry day of every lockbox month of the calendar (June 2024
on), both indexes, purpose "new_feature". PASS: every one is refused. The
name handed is a MADE-UP series: the lock is asked before any price is read,
and if a lock failed nothing real would be computed. (ii) The harness is
asked for a new feature on May and June 2024 (S&P 500, the real panel). PASS:
refused, and the feature is never called.
  SAID BESIDE IT: the same asks are let through for May 2024 (validation),
  for the existing score, and in lockbox mode. The lock is not a blanket no.

P1-G6, the pre-September-2021 lock. Every ask is on a MADE-UP series, so that
no real return dated before 1 September 2021 is computed even where the gate
itself lets one through.
  (a) With the registry as it is ("not run"): the returns door asked for a
  21-trading-day return entered on the entry day of every month of the
  calendar before September 2021 (January 2016 to August 2021), both indexes,
  for the purposes "new_feature", "existing_score", "lockbox" and
  "reproduce_stored". PASS: every one refused, but for the one registered
  exception (reproducing the stored S&P 400 result from 28 July 2021), which
  is shown let through. And the harness asked for the existing score on July
  and August 2021: refused, the feature never called. The purpose "h2016" is
  the key of the one run and is never used on the real registry here.
  (b) With a result recorded: a copy of the registry in a temporary folder,
  the test's `result` changed to a made-up text. PASS: the same asks, on a
  fixed sample of the months (each January, and August 2021), are allowed and
  give a number. Said beside it: with a result recorded the key "h2016" is
  refused (it runs once).
  (c) With the entry missing or unreadable, each in a temporary folder: no
  file; a file that is not YAML; a registry with no such entry; with the
  entry twice; with the entry and no result. PASS: every ask of the sample
  refused for every one of the five.
  The registry in the repo is never written.

P1-G7, the calibration. S&P 500, the lab's own membership, the validation
months, purpose "new_feature". The 400 random features are ONE draw from the
registered seed, 20261204, in the order written in
research/lab/calibration.py before any number was drawn: one generator; the
names are every key that is a member in any validation month, sorted; first
the plain block (feature, month, name), then the sticky block (feature,
name). Returns are total returns from the lab's one door, with the months
ruled to have no return. Two holds: 21 trading days, and 63 trading days
"sampled monthly", read as every validation month whose 63-day hold passes
the boundary rule, on the monthly step of 21.
  THE COUNTS ARE MADE ON THE DIRECT PATH (research.lab.calibration.summaries:
  the harness's own functions for the rank IC and its summary). THE TIE,
  fixed beforehand: feature 0 of each kind is also put through the whole
  harness, and its mean IC, t and Newey-West t at both holds must be the
  direct path's to 1e-12. If not, no count is judged and the gate does not
  pass.
  BOTH t's ARE JUDGED AGAINST STUDENT'S t at the effective number of
  independent dates less one (the dates at 21 days; the dates times 21 / 63
  at 63 days), two-sided 5% (the owner, 7 Dec 2026, statistics_readings_accepted).
  The Newey-West lag is 0 at 21 days, where it is the platform's t, and 2 at
  63.
  "Four counts in all. At 63 days each count is given for the platform's t
  and for the Newey-West t" is read as SIX numbers: plain and sticky at 21
  days by the platform's t, and plain and sticky at 63 days by each t.
  PASS, as registered: every one of the six is inside 12 to 29. Written in
  the registry beforehand: at 63 days the plain features may land under 12.
  If one does, the gate does not pass by its rule and it is brought to the owner
  with that note. The seed is not changed and nothing is drawn again.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/gate_checks.py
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

import copy  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from engine import screener_validation as validation  # noqa: E402
from engine import universe  # noqa: E402
from research.lab import calendar, calibration, engine_pin, harness, loader, locks, prices, returns, stats  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab.features import existing, interface  # noqa: E402
from research.lab0 import edgar_raw, manifest, rebuild, sectors  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "gate_checks.json"
PLANTED_REPORT = "p1g3_planted_lookahead_sp500"
GATE_2B = HERE.parent / "ws-00" / "results"
SNAPSHOT = "2026-12-02"
INDEXES = ("sp500", "sp400")

# P1-G1: the registry's must_match and pass_if
STORED = {"sp500": {"mean_ic": 0.050, "t": 2.05}, "sp400": {"mean_ic": 0.015, "t": 0.72}}
G1_TOLERANCE = {"mean_ic": 0.005, "t": 0.30}
STEP_DAYS, HORIZON_DAYS = 30, 91
WARMUP_DAYS = validation._PRICE_WARMUP_DAYS
# P1-G2: the registry's must_match, with the addition of 5 Dec 2026 for the S&P 400
BASELINE = {"sp500": {"mean_ic": 0.0274, "t": 1.80, "months": 60}, "sp400": {"mean_ic": 0.0200, "t": 1.47, "months": 59}}
# P1-G3
PLANT_NOISE_MULTIPLE, PLANT_SEED = 3.0, 20261208
# P1-G7
CALIBRATION_HOLDS = (21, 63)
STEP = 21
TIE_WITHIN = 1e-12
FACTOR_COLUMNS = ("f_valuation", "f_growth", "f_profitability", "f_momentum")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def plain(value):
    """A result with every key as text and every date as text, so that it can be written as JSON."""
    if isinstance(value, dict):
        return {str(key): plain(found) for key, found in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [plain(found) for found in value]
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, (date, Path)):
        return str(value)
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        return plain(value.item())
    return value


def say(text: str) -> None:
    print(text, flush=True)


def same(a, b, within: float = 1e-9) -> bool:
    blank_a = a is None or (isinstance(a, float) and a != a)
    blank_b = b is None or (isinstance(b, float) and b != b)
    if blank_a or blank_b:
        return blank_a and blank_b
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= within


def answer(ask) -> tuple[bool, object]:
    """(whether the lock refused, what came back). `ask()` is refused when it raises research.lab.locks.Locked,
    and then what came back is the refusal's own words. Any other error is not caught."""
    try:
        return False, ask()
    except locks.Locked as exc:
        return True, str(exc)[:200]


def of(found: dict) -> str:
    return f"{found['refused']} of {found['asked']}"


# --- what the gates on the lab's own files share ---------------------------------------------------------------

class World:
    """The S&P 500 as the lab has it: its calendar, its months, its members, the door's loader."""

    def __init__(self):
        self.files = prices.default_files()
        spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
        all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
        self.days = calendar.covered(all_days, last_price_day=prices.last_price_day(self.files))
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", "membership_monthly_sp500.parquet")))
        self.months = [calendar.Month(label, the_day(as_of), the_day(entry))
                       for label, as_of, entry in sorted({(row.month, row.as_of, row.entry) for row in table.itertuples()})]
        grid = {month.label: month for month in calendar.month_grid(self.days)}
        wrong = [month.label for month in self.months if month.label in grid and grid[month.label] != month]
        if wrong:
            raise RuntimeError(f"the membership table's months are not the calendar's: {wrong[:5]}")
        self.members = {label: sorted(rows["key"]) for label, rows in table.groupby("month", sort=True)}
        self.validation = [month for month in self.months if calendar.split_of_month(month.label) == "validation"]
        self.no_return = frozenset(prices.default_no_return_months())
        facts = pd.read_parquet(paths.must_exist(paths.panels("phase1", "universe_sp500.parquet")), columns=["month", "ticker", "sector", "market_cap"])
        self.sectors = {(row.month, row.ticker): row.sector for row in facts.itertuples() if isinstance(row.sector, str)}
        self.market_caps = {(row.month, row.ticker): float(row.market_cap) for row in facts.itertuples() if row.market_cap == row.market_cap}
        self._stretches: dict[str, list] = {}
        self.not_loaded: dict[str, str] = {}
        self.made_up = [{"closes": pd.Series(100.0 + 0.01 * np.arange(len(self.days)), index=self.days), "ends": "end of the bars", "link": None}]

    def load_name(self, key: str) -> list:
        """A name's stretches for the returns door. A name the lab cannot load has no price series: its
        return is missing and counted, and the name is kept with the reason."""
        if key not in self._stretches:
            try:
                self._stretches[key] = prices.stretches_for(key, self.files)
            except (ValueError, FileNotFoundError) as exc:
                self.not_loaded[key] = f"{type(exc).__name__}: {str(exc)[:140]}"
                self._stretches[key] = []
        return self._stretches[key]

    def lab_source(self) -> loader.Lab:
        listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
        today = dict(edgar_raw.ticker_map(listing))
        for path in (HERE.parent / "ws-00" / "past_members.csv", HERE / "new_members.csv"):
            with open(path, encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    if row["cik"]:
                        today[row["key"]] = row["cik"]
        earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
        carried = numbers.read_carried_on(HERE / "carried_on.csv")

        def facts_of(cik: str) -> dict | None:
            for folder in ("edgar", "edgar_phase1"):
                path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
                if path.is_file():
                    return edgar_raw.read_json(path)
            return None

        return loader.Lab(self.files, today=today, earlier=earlier, carried=carried, facts_of=facts_of, profile_of=lambda key, cik: None)

    def panel(self, months: list, *, source=None, tables: dict | None = None) -> interface.Panel:
        return interface.Panel(source, months, {month.label: self.members[month.label] for month in months}, universe="sp500", tables=tables)

    def config(self, months: list, *, purpose: str, horizons: tuple, run: dict, source=None, tables: dict | None = None,
               load_name=None, registry=None) -> harness.Config:
        return harness.Config(panel=self.panel(months, source=source, tables=tables), months=months, trading_days=self.days, purpose=purpose,
                              load_name=load_name or self.load_name, horizons=horizons, sectors=self.sectors, market_caps=self.market_caps,
                              spy_closes=None, factor_days=None, no_return=self.no_return, registry=registry, run=run)


# --- P1-G1 -----------------------------------------------------------------------------------------------------

def job_dates(start: date, end: date, today: date) -> list[date]:
    """The monthly job's dates (engine.screener_validation; ws-00/gate1_loop_equality.grid)."""
    last = min(end, today - timedelta(days=HORIZON_DAYS))
    out, current = [], start
    while current <= last:
        out.append(current)
        current += timedelta(days=STEP_DAYS)
    return out


def g1(today: date) -> dict:
    snapshot = paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT))
    stored_all = {row["cache_key"].split(":")[1]: json.loads(row["value_json"]) for row in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    profile_rows = manifest.read_rows(snapshot, "api_cache.profile")
    ciks = edgar_raw.ticker_map(json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8")))
    facts_folder = paths.raw("edgar", "companyfacts")

    def facts_of(cik: str) -> dict | None:
        path = facts_folder / f"CIK{cik}.json.gz"
        return edgar_raw.read_json(path) if path.is_file() else None

    out, passes = {"today": today.isoformat(), "by_index": {}}, True
    for index in INDEXES:
        began = time.time()
        stored, gate_2b = stored_all[index], json.loads((GATE_2B / f"gate2b_{index}.json").read_text(encoding="utf-8"))
        start, end = date.fromisoformat(stored["window_start"]), date.fromisoformat(stored["window_end"])
        dates = job_dates(start, end, today)
        span = (start - timedelta(days=WARMUP_DAYS), min(end + timedelta(days=HORIZON_DAYS), today))
        tickers = [ticker.strip().upper() for ticker in universe.tickers(index)]
        profiles = sectors.profile_inputs(tickers, profile_rows)
        source = loader.Platform(bars_of=lambda ticker, span=span: loader.stored_bars(ticker, *span), cik_of=ciks, facts_of=facts_of,
                                 profile_of=lambda ticker, profiles=profiles: profiles.get(ticker))
        say(f"P1-G1 {index}: {len(tickers)} names x {len(dates)} dates, {dates[0]} to {dates[-1]}; bars read over {span[0]} to {span[1]}")

        rows, left_out = [], []
        for n, day in enumerate(dates, start=1):
            handed = {ticker: source.name(ticker, day, day) for ticker in tickers}
            table = existing.score_names(handed, day, market_cap="engine", left_out=left_out)
            for row in table.to_dict("records"):
                ret = None
                if row["status"] == rebuild.SCORED:
                    fwd = returns.stored_validation_return(source.bars(row["key"]), day, HORIZON_DAYS, universe=index)
                    ret = None if fwd is None else round(fwd, 2)
                rows.append({"date": day, "key": row["key"], "status": row["status"], "score": row["score"],
                             **{column: row[column] for column in FACTOR_COLUMNS}, "ret": ret})
            if n % 10 == 0 or n == len(dates):
                say(f"   {index}: {n} of {len(dates)} dates, {(time.time() - began) / 60:.1f} min")
        frame = pd.DataFrame(rows)
        points = frame[(frame["status"] == rebuild.SCORED) & frame["ret"].notna()]
        ics = stats.ic_by_date(points.rename(columns={"score": "value"}))
        # bar="engine" was added on 8 Dec 2026, after this script ran (the owner: "P1-G1 keeps the engine's function, since it
        # copies production"): the lab's own bar became the exact Student's t that day, and this keeps what P1-G1 ran with.
        summary = stats.summarise(ics, step=STEP_DAYS, horizon=HORIZON_DAYS, bar="engine")
        gap ={"mean_ic": summary["mean"] - STORED[index]["mean_ic"], "t": summary["t"] - STORED[index]["t"]}
        passed = abs(gap["mean_ic"]) <= G1_TOLERANCE["mean_ic"] and abs(gap["t"]) <= G1_TOLERANCE["t"]
        passes = passes and passed

        # said beside it
        no_number = sorted(ticker for ticker in tickers if ticker not in ciks)
        no_facts = sorted(ticker for ticker in tickers if ticker in ciks and not (facts_folder / f"CIK{ciks[ticker]}.json.gz").is_file())
        no_bars = sorted(ticker for ticker in tickers if source.bars(ticker).empty)
        counted = {"no_profile": sorted(set(left_out)), "no_company_number": no_number, "no_facts_file": no_facts, "no_bars": no_bars}
        report = gate_2b["load_report"]
        gate_2b_counted = {"no_profile": sorted(report["no_profile"]), "no_company_number": sorted(report["no_cik"]),
                           "no_facts_file": sorted(report["facts_error"]), "no_bars": sorted(report["no_prices"])}
        saved = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"{index}_R.parquet")))
        saved["date"] = saved["date"].map(the_day)
        for day in sorted(set(saved["date"])):
            locks.check_entry(day, universe=index, purpose="reproduce_stored")          # before a saved return of the day is read
        saved_rows = {(row["key"], row["date"]): row for row in saved.to_dict("records")}
        mine = {(row["key"], row["date"]): row for row in rows}
        differing = []
        for pair in sorted(set(saved_rows) & set(mine)):
            columns = [column for column in ("status", "score", *FACTOR_COLUMNS) if not same(saved_rows[pair][column], mine[pair][column])]
            if not same(saved_rows[pair]["fwd_91d_price"], mine[pair]["ret"]):
                columns.append("return")
            if columns:
                differing.append({"key": pair[0], "date": pair[1].isoformat(), "columns": columns})
        engine_ics = validation.per_date_ics([{"date": row["date"], "score": float(row["score"]), "forward_return_pct": float(row["ret"])}
                                              for row in points.to_dict("records")])
        lab_ics = [ics[day] for day in sorted(ics)]
        out["by_index"][index] = {
            "window": [start.isoformat(), end.isoformat()], "dates": len(dates), "first_date": dates[0].isoformat(), "last_date": dates[-1].isoformat(),
            "bars_read_over": [span[0].isoformat(), span[1].isoformat()], "names": len(tickers),
            "rows": len(rows), "statuses": frame["status"].value_counts().to_dict(),
            "scored_without_a_return": int(((frame["status"] == rebuild.SCORED) & frame["ret"].isna()).sum()), "points": int(len(points)),
            "the_labs_figure": {"mean_ic": summary["mean"], "t": summary["t"], "dates_with_an_ic": summary["n_dates"],
                                "independent_dates": summary["n_dates_eff"], "bar_students_t": summary["t_bar"], "clears_the_bar": summary["significant"]},
            "registered_stored_figure": STORED[index],
            "the_stored_result_as_phase_0_copied_it": {"mean_ic": stored["overall"]["mean_ic"], "t_stat": stored["overall"]["t_stat"],
                                                       "generated_at": stored.get("generated_at")},
            "difference_from_the_stored_figure": gap, "tolerance": G1_TOLERANCE, "passes": passed,
            "said_beside_it": {
                "names_counted": counted, "names_gate_2b_counted": gate_2b_counted, "the_same_names_as_gate_2b": counted == gate_2b_counted,
                "gate_2b_on_file": {"mean_ic": gate_2b["fresh"]["mean_ic"], "t_stat": gate_2b["fresh"]["t_stat"], "n_dates": gate_2b["fresh"]["n_dates"],
                                    "n_points": gate_2b["n_points"], "statuses": gate_2b["statuses"]},
                "difference_from_gate_2bs_own_figure": {"mean_ic": summary["mean"] - gate_2b["fresh"]["mean_ic"],
                                                        "t": summary["t"] - gate_2b["fresh"]["t_stat"]},
                "against_gate_2bs_saved_panel": {"rows_saved": len(saved_rows), "rows_here": len(mine), "rows_in_both": len(set(saved_rows) & set(mine)),
                                                 "only_saved": len(set(saved_rows) - set(mine)), "only_here": len(set(mine) - set(saved_rows)),
                                                 "rows_that_differ": len(differing), "first_differences": differing[:40]},
                "the_engines_own_per_date_ics_on_the_same_points": {
                    "dates": len(engine_ics),
                    "largest_gap_from_the_labs": (max(abs(a - b) for a, b in zip(engine_ics, lab_ics)) if len(engine_ics) == len(lab_ics) and lab_ics else None)}},
            "minutes": round((time.time() - began) / 60, 1)}
        say(f"P1-G1 {index}: mean IC {summary['mean']:+.6f}, t {summary['t']:.4f} on {summary['n_dates']} dates, {len(points)} points | stored "
            f"{STORED[index]['mean_ic']:+.3f}, t {STORED[index]['t']:.2f} | difference {gap['mean_ic']:+.6f}, {gap['t']:+.4f} -> "
            f"{'PASSES' if passed else 'DOES NOT PASS'}")
        say(f"   beside it: the same names as Gate 2b counted: {counted == gate_2b_counted} {({k: len(v) for k, v in counted.items()})} | rows that differ "
            f"from Gate 2b's saved panel: {len(differing)} of {len(set(saved_rows) & set(mine))} | Gate 2b's own figure {gate_2b['fresh']['mean_ic']:+.6f}, "
            f"t {gate_2b['fresh']['t_stat']:.4f}")
    out["passes"] = passes
    return out


# --- P1-G2 -----------------------------------------------------------------------------------------------------

def g2() -> dict:
    out, passes = {"by_index": {}}, True
    for index in INDEXES:
        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        panel["date"], panel["entry"] = panel["date"].map(the_day), panel["entry"].map(the_day)
        dropped = int((panel["entry"] < locks.LOCK_DATE).sum())
        panel = panel[panel["entry"] >= locks.LOCK_DATE].reset_index(drop=True)        # the lock: nothing earlier is kept
        for entry in sorted(set(panel["entry"])):
            locks.check_entry(entry, universe=index, purpose="existing_score")         # before a return of the month is read
        points = panel[panel["in_D"] & (panel["status"] == rebuild.SCORED) & panel["fwd_21d_total"].notna()]
        frame = pd.DataFrame({"date": points["date"], "key": points["key"], "value": points["score_corrected"], "ret": points["fwd_21d_total"]})
        summary = stats.summarise(stats.ic_by_date(frame), step=STEP, horizon=STEP)
        got = {"mean_ic": round(summary["mean"], 4), "t": round(summary["t"], 2), "months": summary["n_dates"]}
        passed = got == BASELINE[index]
        passes = passes and passed
        out["by_index"][index] = {"rows_dropped_by_the_lock": dropped, "rows": int(len(panel)), "points": int(len(points)),
                                  "the_labs_figure": got, "unrounded": {"mean_ic": summary["mean"], "t": summary["t"]},
                                  "bar_students_t": summary["t_bar"], "clears_the_bar": summary["significant"],
                                  "must_match": BASELINE[index], "passes": passed}
        say(f"P1-G2 {index}: {got['mean_ic']:+.4f} (t {got['t']:.2f}) on {got['months']} months, {len(points)} points (dropped by the lock: {dropped} "
            f"rows) | must match {BASELINE[index]['mean_ic']:+.4f} (t {BASELINE[index]['t']:.2f}) on {BASELINE[index]['months']} -> "
            f"{'PASSES' if passed else 'DOES NOT PASS'}")
    out["passes"] = passes
    return out


# --- P1-G3 -----------------------------------------------------------------------------------------------------

def g3(world: World, run: dict) -> dict:
    table, dropped = calibration.returns_table(world.members, world.validation, world.days, STEP, world.load_name, universe="sp500",
                                               purpose="new_feature", no_return=world.no_return)
    ahead = {(row.month, row.key): (None if row.ret != row.ret else float(row.ret)) for row in table.itertuples()}
    feature = calibration.planted(ahead, noise_multiple=PLANT_NOISE_MULTIPLE, seed=PLANT_SEED)
    report = harness.evaluate(feature, world.config(world.validation, purpose="new_feature", horizons=returns.HORIZONS, run=run))
    json_path, md_path = harness.write(report, HERE / "results", PLANTED_REPORT)
    tripped = bool(report["alarm"]["tripped"])
    passed = tripped and report["stamp"] == stats.ALARM_STAMP and report["may_be_recorded_as_tested"] is False
    out = {"months": [world.validation[0].label, world.validation[-1].label], "n_months": len(world.validation),
           "months_dropped_at_21_days": dropped, "noise_multiple": PLANT_NOISE_MULTIPLE, "noise_seed": PLANT_SEED,
           "mean_ic_by_hold": report["ic_decay"], "months_counted_by_hold": {h: report["by_horizon"][h]["months"] for h in report["by_horizon"]},
           "alarm": report["alarm"], "stamp": report["stamp"], "may_be_recorded_as_tested": report["may_be_recorded_as_tested"],
           "alarm_threshold": stats.ALARM_AT, "the_report": [json_path.name, md_path.name], "passes": passed}
    say(f"P1-G3: mean rank IC by hold {({h: round(v, 4) if v is not None else None for h, v in report['ic_decay'].items()})} | alarm tripped: "
        f"{tripped} at {report['alarm']['at']} | stamp {report['stamp']!r} | may be recorded as tested: {report['may_be_recorded_as_tested']} -> "
        f"{'PASSES' if passed else 'DOES NOT PASS'}")
    return out


# --- P1-G4 -----------------------------------------------------------------------------------------------------

def g4(world: World, run: dict) -> dict:
    source = world.lab_source()
    panel = world.panel(world.validation, source=source)
    handed_names, not_handed = 0, {}
    bars = facts = splits = 0
    late = {"bars": [], "filings": [], "splits": []}
    began = time.time()
    for n, month in enumerate(world.validation, start=1):
        view, limit = panel.at(month.as_of), month.as_of.isoformat()
        for key in view.keys():
            try:
                got = view.name(key)
            except (ValueError, FileNotFoundError) as exc:
                not_handed.setdefault(key, f"{type(exc).__name__}: {str(exc)[:140]}")
                continue
            handed_names += 1
            bars += len(got.prices)
            if len(got.prices) and max(got.prices.index) > month.as_of:
                late["bars"].append((key, month.label, str(max(got.prices.index))))
            for metric, found in got.pit.items():
                facts += len(found)
                newest = max((fact["filed"] for fact in found), default="")
                if newest > limit:
                    late["filings"].append((key, month.label, metric, newest))
            splits += len(got.splits)
            if any(day > month.as_of for day, _ in got.splits):
                late["splits"].append((key, month.label))
        panel.forget(month.as_of)
        if n % 10 == 0 or n == len(world.validation):
            say(f"   P1-G4: {n} of {len(world.validation)} months handed over, {(time.time() - began) / 60:.1f} min")
    nothing_late = not any(late.values())

    # (ii) a feature that asks for a later row, through the harness
    months = world.validation[:3]
    later = months[-1].as_of
    made_table = pd.DataFrame({"date": [month.as_of for month in months], "value": [1.0, 2.0, 3.0]})
    label = lambda name: interface.Label(id=name, workstream="phase-1", inputs=("the lab's panel",), lag_rule="none: it reads ahead on purpose",  # noqa: E731
                                         expected_sign=None, literature_ref="registry phase-1.yaml, P1-G4")
    leaks = {
        "a name as of a later scoring day": interface.Feature(label("P1-G4-LATER-NAME"), lambda view, as_of: pd.Series(
            {key: float(len(view.name(key, on=later).prices)) for key in view.keys()})),
        "the view of a later day": interface.Feature(label("P1-G4-LATER-VIEW"), lambda view, as_of: pd.Series(
            {key: float(len(view.at(later).keys())) for key in view.keys()})),
        "a table's rows up to a later day": interface.Feature(label("P1-G4-LATER-TABLE"), lambda view, as_of: pd.Series(
            {key: float(len(view.table("made up", upto=later))) for key in view.keys()})),
    }
    asked = {}
    for what, feature in leaks.items():
        config = world.config(months, purpose="new_feature", horizons=(STEP,), run=run, source=source, tables={"made up": made_table})
        try:
            report = harness.evaluate(feature, config)
            asked[what] = {"error": None, "got_a_report": True, "mean_ic": report["ic_decay"], "stopped_with_lookahead": False}
        except interface.Lookahead as exc:
            asked[what] = {"error": f"Lookahead: {str(exc)[:200]}", "got_a_report": False, "stopped_with_lookahead": True}
        except Exception as exc:  # noqa: BLE001 - any other error is written down: it is not the registered refusal
            asked[what] = {"error": f"{type(exc).__name__}: {str(exc)[:200]}", "got_a_report": False, "stopped_with_lookahead": False}
    every_leak_stopped = all(found["stopped_with_lookahead"] for found in asked.values())
    passed = nothing_late and handed_names > 0 and every_leak_stopped
    out = {"i_what_a_feature_is_handed": {
               "months": len(world.validation), "name_months_handed": handed_names, "bars_handed": bars, "facts_handed": facts, "splits_handed": splits,
               "handed_a_bar_after_the_day": late["bars"][:20], "handed_a_filing_after_the_day": late["filings"][:20],
               "handed_a_split_after_the_day": late["splits"][:20], "nothing_dated_after_the_day": nothing_late,
               "names_the_lab_could_not_hand_over": not_handed},
           "ii_a_feature_that_asks_for_a_later_row": {"scored_on": months[0].as_of.isoformat(), "asks_for": later.isoformat(), "each": asked,
                                                      "every_one_stopped_with_an_error": every_leak_stopped},
           "passes": passed}
    say(f"P1-G4 (i): {handed_names} name-months handed over ({bars} bars, {facts} facts, {splits} splits); dated after the day: "
        f"{len(late['bars'])} bars, {len(late['filings'])} filings, {len(late['splits'])} splits | names not handed over: {len(not_handed)}")
    say(f"P1-G4 (ii): " + "; ".join(f"{what}: {found['error']}" for what, found in asked.items()))
    say(f"P1-G4 -> {'PASSES' if passed else 'DOES NOT PASS'}")
    return out


# --- P1-G5 -----------------------------------------------------------------------------------------------------

def g5(world: World, run: dict) -> dict:
    lockbox = [month for month in world.months if calendar.split_of_month(month.label) == "lockbox" and month.entry <= world.days[-1]]
    door = {}
    for index in INDEXES:
        each = [answer(lambda month=month: returns.forward_return(world.made_up, month.entry, STEP, world.days, universe=index, purpose="new_feature"))
                for month in lockbox]
        door[index] = {"asked": len(each), "refused": sum(got for got, _ in each),
                       "not_refused": [month.label for month, (got, _) in zip(lockbox, each) if not got],
                       "the_refusal": str(each[0][1])[:200] if each else None}
    by_label = {month.label: month for month in world.months}
    called = []
    feature = interface.Feature(interface.Label(id="P1-G5-NEW-FEATURE", workstream="phase-1", inputs=("nothing",), lag_rule="none",
                                                expected_sign=None, literature_ref="registry phase-1.yaml, P1-G5"),
                                lambda view, as_of: called.append(as_of) or pd.Series(0.0, index=view.keys()))
    harness_refused, said = answer(lambda: harness.evaluate(feature, world.config([by_label["2024-05"], by_label["2024-06"]], purpose="new_feature",
                                                                                  horizons=(STEP,), run=run)))
    june, may = by_label["2024-06"], by_label["2024-05"]
    beside = {
        "may_2024_a_new_feature_is_let_through": not answer(lambda: returns.forward_return(world.made_up, may.entry, STEP, world.days,
                                                                                           universe="sp500", purpose="new_feature"))[0],
        "june_2024_the_existing_score_is_let_through": not answer(lambda: locks.check_entry(june.entry, universe="sp500", purpose="existing_score"))[0],
        "june_2024_lockbox_mode_is_let_through": not answer(lambda: locks.check_entry(june.entry, universe="sp500", purpose="lockbox"))[0]}
    passed = (all(found["asked"] > 0 and found["refused"] == found["asked"] for found in door.values()) and harness_refused and not called)
    out = {"lockbox_months": [lockbox[0].label, lockbox[-1].label] if lockbox else [], "i_the_returns_door": door,
           "ii_the_harness": {"months": ["2024-05", "2024-06"], "refused": harness_refused,
                              "what_it_said": said if harness_refused else "it was NOT refused: a report came back",
                              "times_the_feature_was_called": len(called)},
           "said_beside_it": beside, "passes": passed}
    say(f"P1-G5 (i): the door refused {({index: of(found) for index, found in door.items()})} lockbox months ({out['lockbox_months']}) | "
        f"(ii) the harness refused: {harness_refused}, feature called {len(called)} times | beside: {beside} -> "
        f"{'PASSES' if passed else 'DOES NOT PASS'}")
    return out


# --- P1-G6 -----------------------------------------------------------------------------------------------------

def registry_variants(folder: Path) -> dict[str, Path]:
    """The temporary registries of (b) and (c). The registry in the repo is read once and never written."""
    real = yaml.safe_load(locks.REGISTRY.read_text(encoding="utf-8"))

    def changed(change) -> str:
        data = copy.deepcopy(real)
        for block in data.values():
            if isinstance(block, list):
                for n, entry in enumerate(block):
                    if isinstance(entry, dict) and entry.get("id") == locks.TEST_ID:
                        change(block, n, entry)
                        return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        raise RuntimeError(f"{locks.TEST_ID} is not in the registry")

    def drop_result(block, n, entry):
        del entry["result"]

    texts = {
        "b_a_result_recorded": changed(lambda block, n, entry: entry.__setitem__("result", "a made-up result, written for gate check P1-G6 only")),
        "c_not_yaml": "gates:\n  - id: WS00-H2016\n    result: [not closed\n  : :\n",
        "c_no_such_entry": changed(lambda block, n, entry: block.pop(n)),
        "c_the_entry_twice": changed(lambda block, n, entry: block.append(copy.deepcopy(entry))),
        "c_the_entry_with_no_result": changed(drop_result),
    }
    out = {}
    for name, text in texts.items():
        out[name] = folder / f"{name}.yaml"
        out[name].write_text(text, encoding="utf-8")
    out["c_no_file"] = folder / "there_is_no_such_file.yaml"
    return out


def g6(world: World, run: dict) -> dict:
    early = [month for month in world.months if month.entry < locks.LOCK_DATE]
    sample = [month for month in early if month.label.endswith("-01") or month.label == "2021-08"]
    purposes = ("new_feature", "existing_score", "lockbox", "reproduce_stored")

    def asks(months, registry=None, which=purposes):
        """[(month, index, purpose, refused, what came back)] through the returns door on the made-up series."""
        found = []
        for month in months:
            for index in INDEXES:
                for purpose in which:
                    got, back = answer(lambda: returns.forward_return(world.made_up, month.entry, STEP, world.days, universe=index, purpose=purpose,
                                                                      registry=registry))
                    found.append((month, index, purpose, got, back))
        return found

    def the_exception(month, index, purpose) -> bool:
        return purpose == "reproduce_stored" and index == "sp400" and month.entry >= locks.SP400_STORED_WINDOW_START

    # (a) the registry as it is
    a = asks(early)
    a_rule = [item for item in a if not the_exception(*item[:3])]
    a_exception = [item for item in a if the_exception(*item[:3])]
    called = []
    feature = interface.Feature(interface.Label(id="P1-G6-EXISTING-SCORE", workstream="phase-1", inputs=("nothing",), lag_rule="none",
                                                expected_sign=None, literature_ref="registry phase-1.yaml, P1-G6"),
                                lambda view, as_of: called.append(as_of) or pd.Series(0.0, index=view.keys()))
    by_label = {month.label: month for month in world.months}
    harness_refused, said = answer(lambda: harness.evaluate(feature, world.config(
        [by_label["2021-07"], by_label["2021-08"]], purpose="existing_score", horizons=(STEP,), run=run, load_name=lambda key: world.made_up)))
    part_a = {"registry_reads": "not run" if not locks.h2016_recorded() else "A RESULT IS RECORDED", "months": [early[0].label, early[-1].label],
              "asked": len(a_rule), "refused": sum(item[3] for item in a_rule),
              "not_refused": [(item[0].label, item[1], item[2]) for item in a_rule if not item[3]][:20],
              "the_refusal": str(a_rule[0][4])[:200],
              "the_registered_exception_sp400_from_28_july_2021": [{"month": item[0].label, "entry": item[0].entry.isoformat(), "let_through": not item[3]}
                                                                   for item in a_exception],
              "the_harness": {"months": ["2021-07", "2021-08"], "refused": harness_refused,
                              "what_it_said": said if harness_refused else "it was NOT refused: a report came back",
                              "times_the_feature_was_called": len(called)}}
    a_passes = (not locks.h2016_recorded() and part_a["asked"] > 0 and part_a["refused"] == part_a["asked"] and harness_refused and not called
                and all(item["let_through"] for item in part_a["the_registered_exception_sp400_from_28_july_2021"]))

    with tempfile.TemporaryDirectory() as folder:
        variants = registry_variants(Path(folder))
        # (b) a result recorded
        b = asks(sample, registry=variants["b_a_result_recorded"])
        b_numbers = [item for item in b if not item[3] and isinstance(item[4], dict) and item[4].get("return_pct") is not None]
        h2016 = asks(sample, registry=variants["b_a_result_recorded"], which=("h2016",))
        part_b = {"sample_of_months": [month.label for month in sample], "asked": len(b), "allowed": sum(not item[3] for item in b),
                  "gave_a_number": len(b_numbers), "refused": [(item[0].label, item[1], item[2]) for item in b if item[3]][:20],
                  "what_came_back_of_the_made_up_series": str(b[0][4])[:200],
                  "said_beside_it_the_key_h2016_is_refused_once_a_result_is_recorded": {"asked": len(h2016), "refused": sum(item[3] for item in h2016)}}
        b_passes = part_b["asked"] > 0 and part_b["allowed"] == part_b["asked"] == part_b["gave_a_number"]
        # (c) the entry missing or unreadable
        part_c = {}
        for name in ("c_no_file", "c_not_yaml", "c_no_such_entry", "c_the_entry_twice", "c_the_entry_with_no_result"):
            c = [item for item in asks(sample, registry=variants[name]) if not the_exception(*item[:3])]
            part_c[name] = {"asked": len(c), "refused": sum(item[3] for item in c), "not_refused": [(item[0].label, item[1], item[2]) for item in c if not item[3]][:20]}
        c_passes = all(found["asked"] > 0 and found["refused"] == found["asked"] for found in part_c.values())

    still_not_run = not locks.h2016_recorded()
    passed = a_passes and b_passes and c_passes and still_not_run
    out = {"every_ask_is_on_a_made_up_series": True, "a_the_registry_as_it_is": {**part_a, "passes": a_passes},
           "b_a_result_recorded": {**part_b, "passes": b_passes}, "c_the_entry_missing_or_unreadable": {**part_c, "passes": c_passes},
           "the_registry_in_the_repo_still_reads_not_run": still_not_run, "passes": passed}
    say(f"P1-G6 (a): refused {part_a['refused']} of {part_a['asked']}; the registered exception let through: "
        f"{[item['let_through'] for item in part_a['the_registered_exception_sp400_from_28_july_2021']]}; the harness refused: {harness_refused}, "
        f"feature called {len(called)} times -> {a_passes}")
    say(f"P1-G6 (b): allowed {part_b['allowed']} of {part_b['asked']}, a number for {part_b['gave_a_number']} -> {b_passes} | (c) refused: "
        f"{({name: of(found) for name, found in part_c.items()})} -> {c_passes}")
    say(f"P1-G6 -> {'PASSES' if passed else 'DOES NOT PASS'}")
    return out


# --- P1-G7 -----------------------------------------------------------------------------------------------------

def g7(world: World, run: dict) -> dict:
    labels = [month.label for month in world.validation]
    drawn = calibration.draw(calibration.SEED, calibration.N_FEATURES, labels, world.members)
    say(f"P1-G7: one draw from the seed {calibration.SEED}: {calibration.N_FEATURES} features x {len(labels)} months x {len(drawn.names)} names")
    found, tables, months_counted = {}, {}, {}
    for hold in CALIBRATION_HOLDS:
        table, dropped = calibration.returns_table(world.members, world.validation, world.days, hold, world.load_name, universe="sp500",
                                                   purpose="new_feature", no_return=world.no_return)
        tables[hold] = table
        months_counted[hold] = {"counted": int(table["month"].nunique()), "dropped": dropped, "rows": int(len(table)),
                                "rows_with_a_return": int(table["ret"].notna().sum())}
        for kind in calibration.KINDS:
            found[(kind, hold)] = calibration.summaries(drawn, kind, table, step=STEP, horizon=hold)
            say(f"   P1-G7: {kind} at {hold} trading days: {calibration.counts(found[(kind, hold)])}")

    # THE TIE: feature 0 of each kind through the whole harness
    tie, tie_holds = {}, True
    for kind in calibration.KINDS:
        report = harness.evaluate(calibration.feature(drawn, kind, 0), world.config(world.validation, purpose="new_feature",
                                                                                    horizons=CALIBRATION_HOLDS, run=run))
        for hold in CALIBRATION_HOLDS:
            through, direct = report["by_horizon"][hold]["ic"], found[(kind, hold)][0]
            gaps = {part: (None if through[part] is None or direct[part] is None else abs(through[part] - direct[part]))
                    for part in ("mean", "t", "t_newey_west")}
            ok = (through["n_dates"] == direct["n_dates"] and all(gap is not None and gap <= TIE_WITHIN for gap in gaps.values())
                  and (through["significant"], through["significant_newey_west"]) == (direct["significant"], direct["significant_newey_west"]))
            tie[f"{kind}, {hold} trading days"] = {"through_the_harness": {part: through[part] for part in ("n_dates", "mean", "t", "t_newey_west")},
                                                   "direct": {part: direct[part] for part in ("n_dates", "mean", "t", "t_newey_west")},
                                                   "gaps": gaps, "the_same": ok}
            tie_holds = tie_holds and ok
    say(f"P1-G7: THE TIE (feature 0 of each kind through the whole harness is the direct path's): {'holds' if tie_holds else 'DOES NOT HOLD'}")

    judged, detail = {}, {}
    for (kind, hold), each in found.items():
        tally = calibration.counts(each)
        one = each[0]
        detail[f"{kind}, {hold} trading days"] = {
            **tally, "dates": one["n_dates"], "independent_dates": one["n_dates_eff"], "bar_students_t": one["t_bar"],
            "newey_west_lag": one["newey_west_lag"],
            "mean_of_the_mean_ics": float(np.mean([s["mean"] for s in each])), "sd_of_the_mean_ics": float(np.std([s["mean"] for s in each], ddof=1)),
            "sd_of_the_platform_t": float(np.std([s["t"] for s in each], ddof=1)),
            "sd_of_the_newey_west_t": float(np.std([s["t_newey_west"] for s in each if s["t_newey_west"] is not None], ddof=1)),
            "features_with_no_newey_west_t": sum(s["t_newey_west"] is None for s in each)}
        judged[f"{kind}, {hold} trading days, the platform's t"] = tally["platform_t"]
        if hold != STEP:
            judged[f"{kind}, {hold} trading days, the Newey-West t"] = tally["newey_west_t"]
    inside = {name: calibration.inside(count) for name, count in judged.items()}
    passed = tie_holds and len(judged) == 6 and all(inside.values())
    out = {"seed": calibration.SEED, "features": calibration.N_FEATURES, "accepted_range": list(calibration.ACCEPTED), "expected": 20,
           "months": [labels[0], labels[-1]], "n_months": len(labels), "names_drawn_for": len(drawn.names), "months_by_hold": months_counted,
           "the_tie": {"each": tie, "holds": tie_holds, "within": TIE_WITHIN},
           "the_six_counts": judged, "inside_the_range": inside, "detail": detail,
           "names_the_lab_could_not_load": dict(world.not_loaded), "passes": passed}
    say(f"P1-G7: the six counts {judged} | inside 12 to 29: {inside} -> {'PASSES' if passed else 'DOES NOT PASS'}")
    return out


def main() -> int:
    started = time.time()
    run = engine_pin.require_pin()
    world = World()
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; months {world.months[0].label} to {world.months[-1].label}; validation months "
        f"{world.validation[0].label} to {world.validation[-1].label} ({len(world.validation)})")
    gates = (("P1-G1", lambda: g1(date.today())), ("P1-G2", g2), ("P1-G3", lambda: g3(world, run)), ("P1-G4", lambda: g4(world, run)),
             ("P1-G5", lambda: g5(world, run)), ("P1-G6", lambda: g6(world, run)), ("P1-G7", lambda: g7(world, run)))
    result = {"run": run, "rule": "this script's docstring and research/registry/phase-1.yaml, both committed before the run", "gates": {}}
    for gate_id, check in gates:
        began = time.time()
        try:
            result["gates"][gate_id] = check()
        except Exception as exc:  # noqa: BLE001 - written down, never swallowed: a gate that did not run has not passed
            result["gates"][gate_id] = {"passes": False, "did_not_run": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-3000:]}
            say(f"{gate_id} DID NOT RUN: {type(exc).__name__}: {exc}")
        result["gates"][gate_id]["minutes"] = round((time.time() - began) / 60, 1)
    result["passes"] = {gate_id: bool(found.get("passes")) for gate_id, found in result["gates"].items()}
    result["every_gate_passes"] = all(result["passes"].values())
    result["minutes"] = round((time.time() - started) / 60, 1)
    results.write_new(OUT, plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say("\n" + " | ".join(f"{gate_id} {'PASSES' if ok else 'DOES NOT PASS'}" for gate_id, ok in result["passes"].items()))
    say(f"wrote {OUT.name} | {result['minutes']} min")
    return 0 if result["every_gate_passes"] else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
