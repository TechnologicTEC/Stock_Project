"""
Step 6, part C: the three score bots on the monthly grid (WS00-BT; method fixed
in CHANGELOG.md, 3 Dec 2026, before this ran).

Top 15, Strong Buy and top decile, each decided by its REAL build() through
research/lab0/bot_sim.decide, once a month, from the rebuilt FOUR-factor scores.
Every result here is a proxy for the live six-factor bots.

16 runs, all counted:
  3 strategies x 2 score versions (platform; corrected) x 2 universes
  (S&P 500 alone; S&P 500 and S&P 400 merged by score)            = 12
  Strong Buy with entry and exit moved to the four-factor scores at
  the same rank share as 75 and 70 on the live leaderboard        =  4

58 monthly runs, entries 1 Oct 2021 to 1 Jul 2026, valued to 31 Jul 2026.
NO date before either index's stored window.

Run from the repo root:
    python research/workstreams/ws-00/bt_score_bots.py
Writes research/workstreams/ws-00/results/bt_score_bots.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from bisect import bisect_left, bisect_right  # noqa: E402
from datetime import date, datetime, time  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import pvariance  # noqa: E402

import pandas as pd  # noqa: E402

from engine import cache, screener  # noqa: E402
from engine.bot import performance  # noqa: E402
from engine.bot.strategies import score_threshold  # noqa: E402
from research.lab0 import bot_audit, bot_sim, manifest, past_prices, perf  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
ALL, PAST = RAW / "alpaca" / "all_adjusted", RAW / "alpaca" / "past_members"
OUT = HERE / "results" / "bt_score_bots.json"

END = date(2026, 7, 31)
LO, HI = date(2021, 6, 1), date(2026, 12, 1)
START_CASH = 10_000.0
COSTS = (10.0, 17.0)
LIVE_SESSIONS = 64
FOUR = ("valuation", "growth", "profitability", "momentum")
STRATEGIES = ("composite_rebalance", "score_threshold", "top_decile_long")
VERSIONS = {  # member flag, score column, valuation column
    "platform": ("in_A", "score", "f_valuation"),
    "corrected": ("in_D", "score_corrected", "f_valuation_corrected"),
}
UNIVERSES = {"sp500": ("sp500",), "merged": ("sp500", "sp400")}


class Prices:
    """Fully adjusted open and close per name, loaded once."""

    def __init__(self):
        self._names: dict = {}

    def get(self, key: str) -> dict | None:
        if key not in self._names:
            self._names[key] = self._load(key)
        return self._names[key]

    def _load(self, key: str) -> dict | None:
        stem = past_prices.file_stem(key)
        full_path = ALL / f"{stem}.json"
        if not full_path.is_file():
            return None
        full = {date.fromisoformat(d): c for d, c in
                json.loads(full_path.read_text(encoding="utf-8"))["rows"] if c}
        past_path = PAST / f"{stem}.json"
        if past_path.is_file():
            bars = [{**r, "date": date.fromisoformat(r["date"])}
                    for r in json.loads(past_path.read_text(encoding="utf-8"))["rows"]]
        else:
            bars = cache.get_price_history(key, "alpaca", LO, HI)
        opens = {}
        for bar in bars:
            day = bar["date"]
            if day in full and bar.get("open") and bar.get("close"):
                opens[day] = bar["open"] * full[day] / bar["close"]
        if not full:
            return None
        days = sorted(full)
        return {"days": days, "close": full, "open": opens, "last": days[-1]}

    def close_on_or_before(self, key: str, day: date) -> float | None:
        series = self.get(key)
        if not series:
            return None
        i = bisect_right(series["days"], day)
        return series["close"][series["days"][i - 1]] if i else None

    def open_on(self, key: str, day: date) -> float | None:
        series = self.get(key)
        return series["open"].get(day) if series else None


def load_panels() -> dict:
    return {u: pd.read_parquet(PANELS / f"panel_M_{u}.parquet") for u in ("sp500", "sp400")}


def rows_for(panels: dict, score_date: date, version: str, universe: str) -> list[dict]:
    """The ranking a run reads, built with the engine's own ranking functions."""
    member, score_col, valuation_col = VERSIONS[version]
    parts = []
    for index in UNIVERSES[universe]:
        frame = panels[index]
        frame = frame[(frame["date"] == score_date) & frame[member] & frame[score_col].notna()]
        rows = []
        for r in frame.itertuples(index=False):
            factors = {"valuation": getattr(r, valuation_col), "growth": r.f_growth,
                       "profitability": r.f_profitability, "momentum": r.f_momentum}
            covered = sum(screener.FACTOR_WEIGHTS[f] for f, v in factors.items() if v == v and v is not None)
            if covered < screener.MIN_FACTOR_WEIGHT - 1e-9:
                continue
            rows.append({"ticker": r.key, "score": round(float(getattr(r, score_col)), 1),
                         "factor_scores": factors})
        parts.append((index, {"rows": screener._rerank(rows)}))
    if len(parts) == 1:
        return [dict(r, universe=parts[0][0]) for r in parts[0][1]["rows"]]
    return screener.merge_leaderboards(parts)


def matched_thresholds() -> dict:
    """Four-factor scores at the rank share that 75 and 70 cut on the saved
    live (six-factor) leaderboards. One pair per universe."""
    saved = {}
    for row in manifest.read_rows(RAW / "prod_snapshot" / "2026-12-02", "api_cache.leaderboard"):
        blob = json.loads(row["value_json"])
        saved[blob["universe"]] = blob
    out = {}
    for universe, parts in UNIVERSES.items():
        rows = (screener.merge_leaderboards([(p, saved[p]) for p in parts]) if len(parts) > 1
                else saved[parts[0]]["rows"])
        four = []
        for r in rows:
            factors = {f: screener.FactorResult(score=r["factor_scores"].get(f), reasons=[]) for f in FOUR}
            value = screener.combine_factor_scores(factors)
            if value is not None:
                four.append(value)
        four.sort(reverse=True)
        k_entry = sum(1 for r in rows if (r.get("score") or 0) >= score_threshold.ENTRY_SCORE)
        k_exit = sum(1 for r in rows if (r.get("score") or 0) >= score_threshold.EXIT_SCORE)
        out[universe] = {"names": len(rows), "at_or_over_75_on_six": k_entry,
                         "at_or_over_70_on_six": k_exit,
                         "at_or_over_75_on_four": sum(1 for v in four if v >= 75),
                         "entry_four": four[k_entry - 1], "exit_four": four[k_exit - 1]}
    return out


def simulate(strategy: str, config: dict, schedule: list, sessions: list, ranking, prices: Prices,
             cost_bps: float) -> dict:
    book = bot_sim.Book(cash=START_CASH)
    history, equity = [], {}
    by_entry = {entry: score_date for score_date, entry in schedule}
    notes = {"delisted": [], "errors": [], "refused": 0, "months": 0, "holdings": []}
    for day in sessions:
        for key in list(book.qty):                         # a held name that has stopped trading
            series = prices.get(key)
            if series["last"] < day:
                book.cash += book.qty.pop(key) * series["close"][series["last"]]
                notes["delisted"].append((day.isoformat(), key))
        if day in by_entry:
            rows = ranking(by_entry[day])
            before = sessions[sessions.index(day) - 1] if sessions.index(day) else day
            marks = {k: prices.close_on_or_before(k, before) for k in book.qty}
            run = bot_sim.decide(
                strategy, today=day, now=datetime.combine(day, time(12, 30)), config=config,
                cash=book.cash, positions=book.positions(marks), open_orders=[],
                extras={"rows": rows, "leaderboard": {"rows": rows},
                        "decisions": bot_sim.recent(history, 400)},
                journal_rows=history, run_id=f"bt-{day}")
            history.extend(run.rows)
            if run.error:
                notes["errors"].append((day.isoformat(), run.error))
            notes["refused"] += len(run.refused)
            notes["months"] += 1
            book.queue(run)
            book.fill_at_open({o.ticker.upper(): prices.open_on(o.ticker.upper(), day)
                               for o, _ in book.queued},
                              when=datetime.combine(day, time(14, 30)), cost_bps=cost_bps)
            notes["holdings"].append(len(book.qty))
        equity[day] = book.equity({k: prices.close_on_or_before(k, day) for k in book.qty})
    notes.update(cancelled_for_no_price=len(book.cancelled), cost_paid=book.cost_paid,
                 traded=book.traded)
    return {"equity": equity, "notes": notes}


def equal_weight(schedule: list, ranking, prices: Prices) -> float:
    """Growth of every ranked name held at equal weight, re-formed monthly,
    open to open, no cost. The last month runs to END's close."""
    value = 1.0
    entries = [entry for _, entry in schedule]
    for i, (score_date, entry) in enumerate(schedule):
        nxt = entries[i + 1] if i + 1 < len(entries) else None
        gains = []
        for row in ranking(score_date):
            key = row["ticker"]
            start = prices.open_on(key, entry)
            if not start:
                continue
            end = prices.open_on(key, nxt) if nxt else None
            if not end:                                     # stopped trading, or the last month
                end = prices.close_on_or_before(key, nxt or END)
            gains.append(end / start - 1.0)
        value *= 1.0 + sum(gains) / len(gains)
    return value


def main() -> int:
    panels = load_panels()
    shared = sorted(set(panels["sp500"]["date"]) & set(panels["sp400"]["date"]))
    entry_of = {}
    for u, frame in panels.items():
        for d, e in frame[["date", "entry"]].drop_duplicates().itertuples(index=False):
            if d in shared and entry_of.setdefault(d, e) != e:
                raise SystemExit(f"entry day differs between the panels for {d}")
    schedule = [(d, entry_of[d]) for d in shared]
    spy_days = [r["date"] for r in cache.get_price_history("SPY", "alpaca", LO, HI)]
    sessions = [d for d in spy_days if schedule[0][1] <= d <= END]

    spy = {date.fromisoformat(r["date"]): r["adj_close"]
           for r in manifest.read_rows(RAW / "yfinance" / "SPY", "SPY")}
    missing_spy = [d for d in sessions if d not in spy]
    if missing_spy:
        raise SystemExit(f"SPY total-return series lacks {len(missing_spy)} sessions")
    spy_values = [spy[d] for d in sessions]
    spy_rets = performance.daily_returns(spy_values)

    configs = {c["strategy"]: c for c in
               manifest.read_rows(RAW / "prod_snapshot" / "2026-12-03-bots", "table.bot_config")}
    matched = matched_thresholds()
    live = json.loads((HERE / "results" / "bot_live_audit.json").read_text(encoding="utf-8"))
    prices = Prices()
    cache_rows: dict = {}

    def ranking_for(version, universe):
        def get(score_date):
            key = (score_date, version, universe)
            if key not in cache_rows:
                cache_rows[key] = rows_for(panels, score_date, version, universe)
            return cache_rows[key]
        return get

    runs = []
    for strategy in STRATEGIES:
        for version in VERSIONS:
            for universe in UNIVERSES:
                runs.append((strategy, version, universe, "as coded"))
    for version in VERSIONS:
        for universe in UNIVERSES:
            runs.append(("score_threshold", version, universe, "rank-matched"))

    result = {"schedule": {"runs_per_backtest": len(schedule), "first_entry": schedule[0][1].isoformat(),
                           "last_entry": schedule[-1][1].isoformat(), "valued_to": END.isoformat(),
                           "sessions": len(sessions)},
              "matched_thresholds": matched, "runs": [], "n_runs_counted": len(runs)}
    years = (sessions[-1] - sessions[0]).days / 365.25
    spy_growth = perf.growth_per_year(spy_values[0], spy_values[-1], sessions[0], sessions[-1])
    result["spy"] = {"growth_per_year": spy_growth,
                     "annualised_volatility": bot_audit.annualised_volatility(spy_values),
                     "sharpe": performance.annualised_sharpe(spy_values),
                     "max_drawdown": performance.max_drawdown(spy_values)}
    ew_cache = {}
    for strategy, version, universe, thresholds in runs:
        ranking = ranking_for(version, universe)
        original = (score_threshold.ENTRY_SCORE, score_threshold.EXIT_SCORE)
        if thresholds == "rank-matched":
            score_threshold.ENTRY_SCORE = matched[universe]["entry_four"]
            score_threshold.EXIT_SCORE = matched[universe]["exit_four"]
        try:
            sims = {cost: simulate(strategy, configs[strategy], schedule, sessions, ranking,
                                   prices, cost) for cost in COSTS}
        finally:
            score_threshold.ENTRY_SCORE, score_threshold.EXIT_SCORE = original
        if (version, universe) not in ew_cache:
            ew_cache[(version, universe)] = equal_weight(schedule, ranking, prices) ** (1 / years) - 1
        block = {"strategy": strategy, "scores": version, "universe": universe,
                 "thresholds": thresholds,
                 "names_ranked_first_and_last_month": [len(ranking(schedule[0][0])),
                                                       len(ranking(schedule[-1][0]))],
                 "equal_weight_universe_growth_per_year": ew_cache[(version, universe)]}
        for cost, sim in sims.items():
            values = [sim["equity"][d] for d in sessions]
            rets = performance.daily_returns(values)
            excess = [a - b for a, b in zip(rets, spy_rets)]
            sharpe = performance.annualised_sharpe(values)
            n = sim["notes"]
            average = sum(values) / len(values)
            growth = perf.growth_per_year(START_CASH, values[-1], sessions[0], sessions[-1])
            block[f"{cost:g}bp"] = {
                "growth_per_year": growth, "over_spy_per_year": growth - spy_growth,
                "over_equal_weight_per_year": growth - ew_cache[(version, universe)],
                "annualised_volatility": bot_audit.annualised_volatility(values),
                "sharpe": sharpe, "sharpe_se": performance.sharpe_stderr(len(rets), sharpe),
                "max_drawdown": performance.max_drawdown(values),
                "turnover_per_year": n["traded"] / average / years,
                "cost_per_year_share_of_equity": n["cost_paid"] / average / years,
                "final_value": values[-1],
                "average_holdings": sum(n["holdings"]) / len(n["holdings"]),
                "months_with_no_holdings": sum(1 for h in n["holdings"] if h == 0),
                "buys_refused_for_cash": n["refused"], "cancelled_for_no_price": n["cancelled_for_no_price"],
                "stopped_trading_while_held": len(n["delisted"]), "data_errors": len(n["errors"]),
                "excess_sharpe_per_day": perf.sharpe_per_period(excess),
                "_excess": excess, "_values": values,
            }
        runs_done = block
        result["runs"].append(runs_done)

    # Deflated Sharpe Ratio across all 16, on daily excess over SPY at 10bp.
    trial = [r["10bp"]["excess_sharpe_per_day"] for r in result["runs"]]
    variance = pvariance(trial)
    result["trials"] = {"n": len(trial), "variance_of_daily_excess_sharpe": variance,
                        "luck_bar_daily": perf.expected_best_sharpe(len(trial), variance),
                        "luck_bar_annualised": perf.expected_best_sharpe(len(trial), variance) * 252 ** 0.5}
    live_name = {"composite_rebalance": "composite_rebalance", "score_threshold": "score_threshold",
                 "top_decile_long": "top_decile_long"}
    for r in result["runs"]:
        for cost in COSTS:
            b = r[f"{cost:g}bp"]
            excess, values = b.pop("_excess"), b.pop("_values")
            if cost == 10.0:
                b["deflated_sharpe_vs_spy"] = perf.deflated_sharpe(
                    excess, n_trials=len(trial), variance_of_trials=variance)
                b["excess_sharpe_annualised"] = b["excess_sharpe_per_day"] * 252 ** 0.5
                windows = [a - s for a, s in zip(perf.rolling_growth(values, LIVE_SESSIONS),
                                                 perf.rolling_growth(spy_values, LIVE_SESSIONS))]
                ordered = sorted(windows)
                live_excess = live["strategies"][live_name[r["strategy"]]]["returns"]["bot_minus_spy_total"]
                b["rolling_excess_over_spy"] = {
                    "window_sessions": LIVE_SESSIONS, "windows": len(windows),
                    "p05": ordered[int(0.05 * len(ordered))], "median": ordered[len(ordered) // 2],
                    "p95": ordered[int(0.95 * len(ordered))], "live_excess": live_excess,
                    "live_percentile": perf.percentile_rank(live_excess, windows)}
        b = r["10bp"]
        print(f"{r['strategy']:20} {r['scores']:9} {r['universe']:6} {r['thresholds']:12} "
              f"growth/yr {b['growth_per_year']:+6.1%} vs SPY {b['over_spy_per_year']:+6.1%} "
              f"vs equal-weight {b['over_equal_weight_per_year']:+6.1%} | vol {b['annualised_volatility']:.0%} "
              f"Sharpe {b['sharpe']:.2f}+-{b['sharpe_se']:.2f} fall {b['max_drawdown']:.0%} | "
              f"turnover {b['turnover_per_year']:.1f}x cost {b['cost_per_year_share_of_equity']:.2%} | "
              f"hold {b['average_holdings']:.0f} | DSR {b['deflated_sharpe_vs_spy']:.2f} | "
              f"17bp {r['17bp']['growth_per_year']:+.1%}")
    print(f"SPY: growth/yr {spy_growth:+.1%}, vol {result['spy']['annualised_volatility']:.0%}, "
          f"Sharpe {result['spy']['sharpe']:.2f}, fall {result['spy']['max_drawdown']:.0%}")
    print(f"matched thresholds: {matched}")
    print(f"luck bar across {len(trial)} runs: {result['trials']['luck_bar_annualised']:.2f} "
          "(annualised excess Sharpe the best of 16 worthless runs would show)")
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
