"""Red-team check of WS-06: the headline numbers recomputed from the month-by-month figures saved in the 26 result files,
then every figure of the findings report's tables held against them.

    python -m research.reviews.ws_06.recompute_numbers

It reads the 26 result files, research/findings/ws_06.md and research/registry/ws_06.yaml. It reads no price and no
return, and it does not import the harness or its statistics: the formulas are written again here. A figure that cannot
be made again from what is saved is compared with the stored figure only, and is counted apart ("stored")."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import yaml
from scipy import stats as sps

from research.lab import results

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[2]
RUNS = TOP / "research" / "workstreams" / "ws_06" / "results"
OUT = HERE / "results" / "recompute_numbers.json"
IDS = ["REV1M", "LOWVOL", "SEASON", "HIGH52", "REVIND", "INDMOM", "GOLDEN", "RSI", "MACD", "BOLL", "LOWIVOL", "STEADY", "RESMOM"]
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
TOL = 1e-9

agree: dict[str, list] = {}          # field -> [checked, largest gap]
disagree: list[dict] = []            # recomputed against stored
odd: list[str] = []
cells = Counter()                    # report cells checked, by what they were held against
bad_cells: list[dict] = []


def same(field, who, stored, mine):
    """Hold a stored value against a recomputed one."""
    row = agree.setdefault(field, [0, 0.0])
    row[0] += 1
    if isinstance(mine, (bool, str, list)) or mine is None or stored is None:
        ok = stored == mine
    else:
        gap = abs(float(stored) - float(mine))
        ok = gap <= TOL
        row[1] = max(row[1], gap)
    if not ok:
        disagree.append({"who": who, "field": field, "stored": stored, "recomputed": mine})


def bar(n, alpha=0.05):
    return float(sps.t.ppf(1 - alpha / 2, n - 1))


def tstat(series: dict) -> dict:
    x = np.array(list(series.values()), dtype=float)
    n = len(x)
    if n < 2:
        return {"n": n, "mean": float(x.mean()) if n else None, "sd": None, "t": None}
    sd = float(x.std(ddof=1))
    return {"n": n, "mean": float(x.mean()), "sd": sd, "t": float(x.mean() / (sd / np.sqrt(n)))}


def between(series, first, last):
    return {d: v for d, v in series.items() if first <= d[:7] <= last}


def month_no(day):
    return int(day[:4]) * 12 + int(day[5:7]) - 1


def yes(flag):
    return "yes" if flag else "no"


def tiers() -> dict:
    found = {}

    def walk(node):
        if isinstance(node, dict):
            if str(node.get("id", "")).startswith("WS06-"):
                found[node["id"]] = {"tier": node.get("tier"), "sign": node.get("predicted_sign")}
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(yaml.safe_load((TOP / "research" / "registry" / "ws_06.yaml").read_text(encoding="utf-8")))
    return found


def recompute(name, index, tier) -> tuple[dict, dict]:
    raw = json.loads((RUNS / f"WS06-{name}_{index}.json").read_text(encoding="utf-8"))
    who = f"{name} {index}"
    at21 = raw["by_horizon"]["21"]
    ic, series = at21["ic"], at21["ic"]["by_date"]
    m = {"headline": tstat(series), "tier": tier}
    h = m["headline"]
    h["bar5"], h["bar05"] = bar(h["n"]), bar(h["n"], 0.005)
    # 1. headline
    for key, mine in (("n_dates", h["n"]), ("n_dates_eff", float(h["n"])), ("mean", h["mean"]), ("sd", h["sd"]), ("t", h["t"]), ("t_bar", h["bar5"])):
        same(f"1 headline {key}", who, ic[key], mine)
    same("1 both_bars.t", who, ic["both_bars"]["t"], h["t"])
    same("1 both_bars.students_bar", who, ic["both_bars"]["students_bar"], h["bar5"])
    clears5 = abs(h["t"]) > max(h["bar5"], ic["both_bars"]["noise_bar"])
    same("1 both_bars.clears_both", who, ic["both_bars"]["clears_both"], clears5)
    clears05 = None
    if "tier_b" in ic:
        same("1 tier_b.t", who, ic["tier_b"]["t"], h["t"])
        same("1 tier_b.students_bar", who, ic["tier_b"]["students_bar"], h["bar05"])
        clears05 = abs(h["t"]) > max(h["bar05"], ic["tier_b"]["noise_bar"])
        same("1 tier_b.clears_both", who, ic["tier_b"]["clears_both"], clears05)
    verdict = raw["verdict_at_the_registered_tier"]
    if index == "sp500":
        held = ic["both_bars"] if tier == "A" else ic["tier_b"]
        m["clears"] = clears5 if tier == "A" else clears05
        m["bar_at_tier"], m["noise_at_tier"] = (h["bar5"] if tier == "A" else h["bar05"]), held["noise_bar"]
        for key, mine in (("tier", tier), ("t", h["t"]), ("students_bar", m["bar_at_tier"]), ("noise_bar", held["noise_bar"]),
                          ("clears_both", m["clears"]), ("reads", "clears both bars" if m["clears"] else "not shown")):
            same(f"1 verdict.{key}", who, verdict[key], mine)
        # 5. p
        m["students_p"] = float(2 * sps.t.sf(abs(h["t"]), h["n"] - 1))
        f = raw["fdr_input"]
        same("5 fdr students_p", who, f["students_p"], m["students_p"])
        m["p"] = max(m["students_p"], f["share_of_noise_at_or_beyond_the_t"])
        m["p_is"] = "students" if m["students_p"] >= f["share_of_noise_at_or_beyond_the_t"] else "noise share"
        same("5 fdr p = larger of the two", who, f["p"], m["p"])
        same("5 fdr t", who, f["t"], h["t"])
    else:
        same("1 verdict absent in the S&P 400", who, verdict, None)
        clause = raw["the_sp400s_clause"]
        m["side"] = h["mean"] > 0
        same("7 clause mean", who, clause["mean"], h["mean"])
        same("7 clause on_the_predicted_side", who, clause["on_the_predicted_side"], m["side"])
        if tier == "B":
            same("7 clause clears_both_at_5_percent", who, clause["clears_both_at_5_percent"], clears5)
        m["clears5"] = clears5
    m["noise5"] = ic["both_bars"]["noise_bar"]
    # 2. splits
    for split, first, last in (("discovery", "2016-01", "2021-10"), ("validation", "2021-11", "2024-05")):
        mine, stored = tstat(between(series, first, last)), at21["by_split"][split]
        m[split] = mine
        for a, b in (("n_dates", "n"), ("mean", "mean"), ("sd", "sd"), ("t", "t")):
            same(f"2 {split} {a}", who, stored[a], mine[b])
        same(f"2 {split} t_bar", who, stored["t_bar"], bar(mine["n"]))
        same(f"2 {split} sign.holds", who, stored["sign"]["holds"], mine["mean"] > 0)
        same(f"2 {split} predicted_sign", who, stored["sign"]["predicted_sign"], 1)
    # 3. incremental
    inc = at21["incremental"]
    mine = m["incremental"] = tstat(inc["ic"]["by_date"])
    for a, b in (("n_dates", "n"), ("mean", "mean"), ("sd", "sd"), ("t", "t")):
        same(f"3 incremental {a}", who, inc["ic"][a], mine[b])
    same("3 incremental sign.holds", who, inc["ic"]["sign"]["holds"], mine["mean"] > 0)
    same("3 incremental measured_on.months", who, inc["measured_on"]["months"], mine["n"])
    # 4. longer holds
    m["longer"] = {}
    for hold, every in (("63", 3), ("126", 6)):
        lic = raw["by_horizon"][hold]["ic"]
        apart = lic["non_overlapping"]
        fixed = apart["by_offset"][apart["fixed_offset"]]
        mine_dates = sorted(d for d in lic["by_date"] if (month_no(d) - month_no("2016-01-01")) % every == 0)
        same("4 dates (every 3rd / 6th calendar month from 2016-01)", f"{who} {hold}", fixed["dates"], mine_dates)
        one = tstat({d: lic["by_date"][d] for d in fixed["dates"]})
        one["bar5"] = bar(one["n"])
        both = apart["both_bars"]
        same("4 n_dates", f"{who} {hold}", fixed["n_dates"], one["n"])
        same("4 mean", f"{who} {hold}", fixed["mean"], one["mean"])
        same("4 t", f"{who} {hold}", both["t"], one["t"])
        same("4 students_bar", f"{who} {hold}", both["students_bar"], one["bar5"])
        one["noise"] = both["noise_bar"]
        one["clears"] = abs(one["t"]) > max(one["bar5"], one["noise"])
        one["stored_clears"] = both["clears_both"]
        one["students_alone"] = abs(one["t"]) > one["bar5"]
        same("4 clears_both", f"{who} {hold}", both["clears_both"], one["clears"])
        m["longer"][hold] = one
    # the plain means at each hold
    m["decay"] = {hold: tstat(raw["by_horizon"][hold]["ic"]["by_date"])["mean"] for hold in ("21", "63", "126", "252")}
    for hold, mean in m["decay"].items():
        same("extra ic_decay", f"{who} {hold}", raw["ic_decay"][hold], mean)
    # 6. neutral rows; price-only has no series
    for row in ("sector_neutral", "size_neutral"):
        m[row] = tstat(at21[row]["ic"]["by_date"])
        for a, b in (("n_dates", "n"), ("mean", "mean"), ("t", "t")):
            same(f"6 {row} {a}", who, at21[row]["ic"][a], m[row][b])
    m["price_only_has_a_series"] = "by_date" in raw["price_only_headline"]
    # blocks, turnover, coverage
    m["blocks"] = {}
    for block, stored in at21["by_three_year_block"].items():
        m["blocks"][block] = tstat(between(series, block[:4] + "-01", block[5:] + "-12"))["mean"]
        same("extra three-year block mean", f"{who} {block}", stored["mean"], m["blocks"][block])
    turn = raw["turnover"]
    m["turnover"] = float(np.mean(list(turn["by_date"].values())))
    same("extra turnover mean", who, turn["mean"], m["turnover"])
    m["cost"] = m["turnover"] * 2 * turn["cost_bps_per_side"] / 100 * 12
    same("extra cost drag", who, turn["cost_drag_pct_a_year"], m["cost"])
    cov = raw["coverage"]
    names, valued = sum(c["names"] for c in cov["by_date"].values()), sum(c["with_a_value"] for c in cov["by_date"].values())
    same("extra coverage names", who, cov["all"]["names"], names)
    same("extra coverage with a value", who, cov["all"]["with_a_value"], valued)
    same("extra membership member_months", who, raw["membership_table"]["member_months"], names)
    m["names"], m["valued_pct"] = names, 100 * valued / names
    measured = [c for d, c in cov["by_date"].items() if d in series]
    m["valued_pct_in_measured"] = 100 * sum(c["with_a_value"] for c in measured) / sum(c["names"] for c in measured)
    m["lost"] = len(cov["by_date"]) - h["n"]
    # by direction: the months' direction is not saved, the counts are
    up, down = at21["by_market_direction"]["up"], at21["by_market_direction"]["down"]
    pooled = (up["mean"] * up["n_dates"] + down["mean"] * down["n_dates"]) / (up["n_dates"] + down["n_dates"])
    if up["n_dates"] + down["n_dates"] == h["n"]:
        same("extra up/down means, weighted, give the headline", who, pooled, h["mean"])
    else:
        odd.append(f"{who}: up and down months are {up['n_dates']} + {down['n_dates']}, the headline {h['n']}")
    # oddities
    for hold, block in raw["by_horizon"].items():
        d = list(block["ic"]["by_date"])
        if any(not "2016-01" <= x[:7] <= "2024-05" for x in d):
            odd.append(f"{who} {hold}: a date outside 2016-01 to 2024-05")
        if len({x[:7] for x in d}) != len(d):
            odd.append(f"{who} {hold}: two dates in one month")
        if any(int(x[8:]) > 4 for x in d):
            odd.append(f"{who} {hold}: an entry day after the 4th: {[x for x in d if int(x[8:]) > 4][:4]}")
        nos = sorted(month_no(x) for x in d)
        gaps = [f"{n // 12}-{n % 12 + 1:02d}" for n in range(nos[0], nos[-1]) if n not in nos]
        if gaps and hold == "21":
            odd.append(f"{who} {hold}: months missing inside the series: {gaps}")
        if any(v is None or abs(v) > 1 for v in block["ic"]["by_date"].values()):
            odd.append(f"{who} {hold}: an IC that is missing or beyond 1")
        dropped = sum(block["months"].get("dropped", {}).values())
        if block["months"]["counted"] + dropped != 101:
            odd.append(f"{who} {hold}: months counted {block['months']['counted']} + dropped {dropped} are not 101")
        # no hold may cross from discovery into validation, or out of the window
        steps = int(hold) // 21
        for x in d:
            n = month_no(x)
            if n <= month_no("2021-10-01") < n + steps - 1 or n + steps - 1 > month_no("2024-05-01"):
                odd.append(f"{who} {hold}: {x} looks like a hold across a boundary")
    few = cov["too_few_names"]["months"]
    if len(few) + h["n"] != 101 or any(d[:7] in few for d in series):
        odd.append(f"{who}: too_few_names {len(few)} and {h['n']} dates do not make 101")
    if set(inc["ic"]["by_date"]) != set(series):
        odd.append(f"{who}: the incremental row has {mine['n']} months, the headline {h['n']}; "
                   f"differs in {sorted(set(inc['ic']['by_date']) ^ set(series))}")
    return raw, m


def cell(line_no, label, printed, expected, kind):
    """One report cell. kind: recomputed / mixed (a stored noise bar beside recomputed figures) / stored."""
    cells[kind] += 1
    if printed != expected:
        bad_cells.append({"line": line_no, "cell": label, "report": printed, "expected": expected, "held_against": kind})


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def slashes(values, how="+.4f"):
    return " / ".join(format(v, how) for v in values)


def clause_text(m):
    text = f"on the predicted side: {yes(m['side'])}"
    return text + (f"; clears both bars at 5%: {yes(m['clears5'])}" if m["tier"] == "B" else "")


def check_report(lines, raws, mine):
    text = "\n".join(lines)
    longer = [(n, i, hold, mine[n, i]["longer"][hold]) for n in IDS for i in INDEXES for hold in ("63", "126")]
    clear = [row for row in longer if row[3]["clears"]]

    def table(starts):
        at = next(i for i, l in enumerate(lines) if l.startswith(starts))
        out, i = [], at + 2
        while lines[i].startswith("|"):
            out.append((i + 1, split_row(lines[i])))
            i += 1
        return out

    rows = table("| ID | Hypothesis |")
    assert len(rows) == 13
    for name, (no, got) in zip(IDS, rows):
        a, b = mine[name, "sp500"], mine[name, "sp400"]
        want = [(f"WS06-{name}", "recomputed"), None, ("+1", "recomputed"), (a["tier"], "recomputed"), (f"{a['headline']['mean']:+.4f}", "recomputed"),
                (f"{a['headline']['t']:+.2f}", "recomputed"), (f"{a['bar_at_tier']:.2f}", "recomputed"), (f"{a['noise_at_tier']:.2f}", "stored"),
                ("clears both bars" if a["clears"] else "not shown", "mixed"),
                (f"{raws[name, 'sp500']['price_only_headline']['mean']:+.4f}", "stored"), (f"{b['headline']['mean']:+.4f}", "recomputed"),
                (clause_text(b), "mixed" if a["tier"] == "B" else "recomputed"),
                (f"{a['incremental']['mean']:+.4f} ({a['incremental']['t']:+.2f})", "recomputed"), (f"{a['sector_neutral']['mean']:+.4f}", "recomputed")]
        for k, w in enumerate(want):
            if w:
                cell(no, f"Hypotheses tested, {name}, column {k + 1}", got[k], *w)

    rows = table("| Entry | S&P 500 headline, both bars")
    assert len(rows) == 13
    for name, (no, got) in zip(IDS, rows):
        a, b = mine[name, "sp500"], mine[name, "sp400"]
        want = [(f"WS06-{name}", "recomputed"), ("clears both bars" if a["clears"] else "not shown", "mixed"), (yes(a["discovery"]["mean"] > 0), "recomputed"),
                (yes(a["validation"]["mean"] > 0), "recomputed"), (yes(a["incremental"]["mean"] > 0), "recomputed"),
                (clause_text(b), "mixed" if a["tier"] == "B" else "recomputed"), (f"{a['p']:.4f}", "recomputed" if a["p_is"] == "students" else "stored")]
        for k, w in enumerate(want):
            cell(no, f"Section 6.4, {name}, column {k + 1}", got[k], *w)

    rows = table("| Entry | Index | Hold")
    cell(0, "Longer holds: number of rows", str(len(rows)), str(len(clear)), "mixed")
    for (name, index, hold, one), (no, got) in zip(clear, rows):
        want = [f"WS06-{name}", INDEXES[index], hold, f"{one['t']:+.2f}", str(one["n"]), f"{one['bar5']:.2f}", f"{one['noise']:.2f}",
                "predicted" if one["t"] > 0 else "wrong"]
        for k, w in enumerate(want):
            cell(no, f"Longer holds, {name} {index} {hold}, column {k + 1}", got[k], w, "stored" if k == 6 else "recomputed")

    rows = table("| Entry | Months measured |")
    assert len(rows) == 13
    for name, (no, got) in zip(IDS, rows):
        a, b = mine[name, "sp500"], mine[name, "sp400"]
        ties = []
        for index in INDEXES:
            t = raws[name, index]["by_horizon"]["21"].get("ties")
            ties.append(f"{t['top_edge']} of {t['n_dates']}" if t else "not in the report")
        want = [(f"WS06-{name}", "recomputed"), (str(a["headline"]["n"]), "recomputed"), (str(a["lost"]), "recomputed"),
                (f"{a['valued_pct']:.1f}%", "recomputed"), (f"{b['valued_pct']:.1f}%", "recomputed"), (ties[0], "stored"), (ties[1], "stored")]
        for k, w in enumerate(want):
            cell(no, f"Coverage, {name}, column {k + 1}", got[k], *w)
        if a["headline"]["n"] != b["headline"]["n"]:
            odd.append(f"{name}: months measured differ between the indexes")

    # each entry's two tables
    for name in IDS:
        begin = next(i for i, l in enumerate(lines) if l.startswith(f"### WS06-{name}:"))
        end = next(i for i in range(begin + 1, len(lines)) if lines[i].startswith("##"))
        found = {}
        for i in range(begin, end):
            if lines[i].startswith("| ") and not lines[i].startswith("|---"):
                got = split_row(lines[i])
                found[got[0]] = (i + 1, got[1:])
        a, b = mine[name, "sp500"], mine[name, "sp400"]
        tier, level = a["tier"], "5%" if a["tier"] == "A" else "0.5%"

        def pair(label, make, kind):
            no, got = found.pop(label)
            for k, index in enumerate(INDEXES):
                w = make(mine[name, index], raws[name, index], index)
                cell(no, f"{name}, {label}, {INDEXES[index]}", got[k], w, kind)

        def verdict(m, raw, index):
            if index == "sp400":
                return "none: the clause below"
            return f"{'clears both bars' if m['clears'] else 'not shown'} (t {m['headline']['t']:+.2f}; bars {m['bar_at_tier']:.2f} and {m['noise_at_tier']:.2f})"

        def the_clause(m, raw, index):
            if index == "sp500":
                return "-"
            more = f" (t {m['headline']['t']:+.2f}; bars {m['headline']['bar5']:.2f} and {m['noise5']:.2f})" if tier == "B" else ""
            return clause_text(m) + more

        def longer_cell(hold):
            def make(m, raw, index):
                one = m["longer"][hold]
                side = "on the predicted side" if one["t"] > 0 else "on the wrong side"
                return (f"t {one['t']:+.2f} on {one['n']} dates; bars {one['bar5']:.2f} and {one['noise']:.2f}: "
                        + (f"clears both, {side}" if one["clears"] else "does not clear both"))
            return make

        def signed(row):
            return lambda m, raw, index: f"{yes(m[row]['mean'] > 0)} ({m[row]['mean']:+.4f})"

        def q(raw):
            return raw["by_horizon"]["21"]["quintiles"]

        found.pop("Judged"), found.pop("Figures, no verdict")
        pair("Headline mean rank IC, 21 trading days", lambda m, r, i: f"{m['headline']['mean']:+.4f} on {m['headline']['n']} months", "recomputed")
        pair(f"Verdict at tier {tier}, both bars at {level}", verdict, "mixed")
        pair("The S&P 400's clause", the_clause, "mixed" if tier == "B" else "recomputed")
        pair("Predicted sign in discovery", signed("discovery"), "recomputed")
        pair("Predicted sign in validation", signed("validation"), "recomputed")
        pair("Incremental IC in the predicted direction", signed("incremental"), "recomputed")
        pair("63 trading days, dates whose holds do not overlap", longer_cell("63"), "mixed")
        pair("126 trading days, dates whose holds do not overlap", longer_cell("126"), "mixed")
        pair("Price-only mean rank IC", lambda m, r, i: f"{r['price_only_headline']['mean']:+.4f}", "stored")
        pair("Fifths, lowest to highest, over the index's mean, %", lambda m, r, i: slashes(q(r)["excess_by_group"], "+.2f"), "stored")
        pair("Fifths rise in order", lambda m, r, i: yes(all(x < y for x, y in zip(q(r)["excess_by_group"], q(r)["excess_by_group"][1:]))), "stored")
        pair("Highest fifth less lowest, %", lambda m, r, i: f"{q(r)['excess_by_group'][-1] - q(r)['excess_by_group'][0]:+.2f}", "stored")
        pair("Top fifth over the equal-weighted index / over SPY, %",
             lambda m, r, i: slashes([r["by_horizon"]["21"]["top_quintile"][k] for k in ("over_universe", "over_spy")], "+.2f"), "stored")
        pair("Mean IC at 21 / 63 / 126 / 252 trading days", lambda m, r, i: slashes(m["decay"].values()), "recomputed")
        pair("Top fifth replaced a month", lambda m, r, i: f"{100 * m['turnover']:.0f}%", "recomputed")
        pair("Cost drag a year", lambda m, r, i: f"{m['cost']:.2f}% at {r['turnover']['cost_bps_per_side']:.0f} basis points a side", "recomputed")
        pair("Incremental IC measured on",
             lambda m, r, i: f"{m['incremental']['n']} months, {r['by_horizon']['21']['incremental']['measured_on']['name_months']} name-months", "mixed")
        pair("Three-year blocks", lambda m, r, i: " / ".join(f"{k} {v:+.4f}" for k, v in sorted(m["blocks"].items())), "recomputed")
        pair("Up markets / down markets", lambda m, r, i: slashes([r["by_horizon"]["21"]["by_market_direction"][k]["mean"] for k in ("up", "down")]), "stored")
        pair("Sector-neutral / size-neutral", lambda m, r, i: slashes([m["sector_neutral"]["mean"], m["size_neutral"]["mean"]]), "recomputed")
        pair("Name-months with a value", lambda m, r, i: f"{m['valued_pct']:.1f}%", "recomputed")
        pair("Known factors: alpha a hold, %", lambda m, r, i: f"{r['factor_exposure']['alpha']:+.2f} (t {r['factor_exposure']['t']['alpha']:+.2f})", "stored")
        pair("Known factors: Mkt-RF / SMB / HML / RMW / CMA / Mom",
             lambda m, r, i: slashes([r["factor_exposure"]["betas"][k] for k in ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")], "+.2f"), "stored")
        if found:
            odd.append(f"{name}: report rows not checked: {list(found)}")

    # sentences: the number is rebuilt and the whole phrase looked for
    def phrase(label, wanted, kind="recomputed"):
        cells[kind] += 1
        if wanted not in text:
            bad_cells.append({"line": None, "cell": label, "report": "phrase not found", "expected": wanted, "held_against": kind})

    best = max(IDS, key=lambda n: mine[n, "sp500"]["headline"]["t"])
    b = mine[best, "sp500"]
    phrase("largest t", f"The largest t on the predicted side is {b['headline']['t']:+.2f} (WS06-{best}), where the lower of its two bars is "
                        f"{min(b['bar_at_tier'], b['noise_at_tier']):.2f}", "mixed")
    three = [n for n in IDS if all(mine[n, "sp500"][r]["mean"] > 0 for r in ("discovery", "validation", "incremental"))]
    side = [n for n in IDS if mine[n, "sp400"]["side"]]
    phrase("three signs", f"{len(three)} of the 13 entries have all three signs as predicted in the S&P 500, and {len(side)} are on the predicted side in the S&P 400")
    low = min(IDS, key=lambda n: mine[n, "sp500"]["p"])
    phrase("smallest p", f"The smallest is {mine[low, 'sp500']['p']:.4f} (WS06-{low})", "mixed")
    phrase("REVIND in the S&P 400", f"in the S&P 400 on a mean rank IC of {mine['REVIND', 'sp400']['headline']['mean']:+.5f}")
    phrase("REVIND again", f"In the S&P 400 the headline is {mine['REVIND', 'sp400']['headline']['mean']:+.5f}")
    tier = Counter(mine[n, "sp500"]["tier"] for n in IDS)
    stamped = sum(r["stamp"] is not None or r["alarm"]["tripped"] for r in raws.values())
    phrase("entries and tiers", f"13 entries, {tier['A']} of tier A and {tier['B']} of tier B, each registered before its run and run once in each index: "
                                f"{len(raws)} reports, of which {stamped} are stamped suspect", "stored")
    wrong = sum(r[3]["t"] < 0 for r in clear)
    phrase("52 rows", f"Of {len(longer)} such rows, {len(clear)} clear both bars, {wrong} of them on the side opposite to the prediction", "mixed")
    phrase("0 of 13", f"{sum(mine[n, 'sp500']['clears'] for n in IDS)} of the 13 headlines clear both bars", "mixed")
    months = [mine[n, "sp500"]["headline"]["n"] for n in IDS]
    phrase("months", f"on {min(months)} to {max(months)} months")
    phrase("member months", f"{mine['REV1M', 'sp500']['names']} member months in the S&P 500 and {mine['REV1M', 'sp400']['names']} in the S&P 400, over 101 months")
    pct = {k: f"{mine[k]['valued_pct_in_measured']:.0f}%" for k in mine if k[0] in ("REVIND", "INDMOM")}
    phrase("industry coverage", f"WS06-REVIND has a value for {pct['REVIND', 'sp500']} of the S&P 500's members and {pct['REVIND', 'sp400']} of the S&P 400's, "
                                f"and WS06-INDMOM for {pct['INDMOM', 'sp500']} and {pct['INDMOM', 'sp400']}")
    refused = {i: {raws[n, i]["names_the_door_refused"]["no_price_file"] for n in IDS} for i in INDEXES}
    phrase("refused names", "The price door refused " + f"{refused['sp500'].pop()} S&P 500 names and {refused['sp400'].pop()} S&P 400 names", "stored")
    if any(refused.values()):
        odd.append("the entries' reports do not all name the same number of refused names")
    over = [n for n in IDS if mine[n, "sp500"]["tier"] == "B" and not min(mine[n, "sp500"]["bar_at_tier"], mine[n, "sp500"]["noise_at_tier"]) > 2]
    phrase("tier B bars above 2", "The bars are higher than that t for every tier B entry" if not over else "(not so)", "mixed")
    # LOWVOL "would not clear at either tier"
    ic = raws["LOWVOL", "sp500"]["by_horizon"]["21"]["ic"]
    phrase("LOWVOL at either tier", "Its headline would not clear at either tier" if not ic["both_bars"]["clears_both"] and not ic["tier_b"]["clears_both"]
           else "(it would)", "mixed")
    return {"longer_that_clear": [{"entry": n, "index": i, "hold": h, **one, "side": "predicted" if one["t"] > 0 else "wrong"} for n, i, h, one in clear],
            "longer_rows": len(longer), "longer_students_alone": [f"{n} {i} {h}" for n, i, h, o in longer if o["students_alone"]],
            "three_signs": three, "sp400_side": side}


def main():
    registered = tiers()
    raws, mine = {}, {}
    for name in IDS:
        for index in INDEXES:
            raws[name, index], mine[name, index] = recompute(name, index, registered[f"WS06-{name}"]["tier"])
            same("registry predicted_sign is +1", f"{name} {index}", registered[f"WS06-{name}"]["sign"], 1)
    lines = (TOP / "research" / "findings" / "ws_06.md").read_text(encoding="utf-8").splitlines()
    report = check_report(lines, raws, mine)
    out = {"tolerance": TOL,
           "stored_against_recomputed": {k: {"checked": n, "largest_gap": gap, "disagree": sum(d["field"] == k for d in disagree)} for k, (n, gap) in agree.items()},
           "disagreements": disagree, "report_cells_checked": dict(cells), "report_cells_that_differ": bad_cells, "report_counts": report, "odd": odd,
           "recomputed": {f"{n} {i}": m for (n, i), m in mine.items()}}
    results.write_new(OUT, out, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps({k: v for k, v in out.items() if k not in ("recomputed",)}, indent=1, default=str))


if __name__ == "__main__":
    main()
