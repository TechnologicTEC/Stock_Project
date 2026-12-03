"""Check each number quoted in research/reports/00-audit.md against its result
file. Reads JSON only. Computes nothing new: a quoted figure passes when a leaf
in the named file rounds to it, on a path containing the given words."""
from research.lab0 import guard
guard.use_scratch()

import json
from pathlib import Path

R = Path("research/workstreams/ws-00/results")
_cache = {}


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, obj


def load(name):
    if name not in _cache:
        _cache[name] = list(leaves(json.loads((R / name).read_text(encoding="utf-8"))))
    return _cache[name]


FAILS = []
N = 0


def chk(name, hints, value, dec=4, scale=1.0, show=False):
    """A numeric leaf on a path containing every hint must round to `value`."""
    global N
    N += 1
    hits = []
    for path, v in load(name):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        if all(h in path for h in hints) and abs(round(v * scale, dec) - value) < 10 ** (-dec) / 2:
            hits.append(path)
    tag = "ok  " if hits else "FAIL"
    if not hits:
        FAILS.append((name, hints, value))
    if show or not hits:
        print(f"{tag} {name} {hints} {value} -> {hits[:2]} ({len(hits)} hits)")
    return hits


def pair(name, hints, ic, t):
    """An IC and its t under the same parent path."""
    global N
    N += 1
    a = chk(name, hints, ic, 4)
    b = chk(name, hints, t, 2)
    parents_a = {p.rsplit("/", 1)[0] for p in a}
    parents_b = {p.rsplit("/", 1)[0] for p in b}
    both = parents_a & parents_b
    if not both:
        FAILS.append((name, hints, ic, t, "no shared parent"))
        print(f"FAIL pair {name} {hints} {ic} ({t}) a={a[:2]} b={b[:2]}")
    return sorted(both)


S1 = "s1_split_test.json"
S34 = "survivorship_stage34.json"
FT = "factor_tables.json"
PT = "step4_panel_tests.json"
RS = "step4_rescored.json"
BL = "bot_live_audit.json"

# ---- Section 3.2 survivorship table (grid R)
for u, f, cells in [
    ("sp500", "composite", [("A", .0499, 2.05), ("B", .0445, 1.77), ("C", .0491, 1.95), ("D", .0478, 1.92), ("A_minus_D", .0021, .34)]),
    ("sp500", "valuation", [("A", .0772, 3.11), ("B", .0664, 2.57), ("C", .0584, 2.23), ("D", .0552, 2.10), ("A_minus_D", .0220, 3.48)]),
    ("sp400", "composite", [("A", .0148, .73), ("B", .0144, .71), ("C", .0437, 2.19), ("D", .0468, 2.47), ("A_minus_D", -.0320, -3.11)]),
    ("sp400", "valuation", [("A", .0551, 2.47), ("B", .0696, 2.85), ("C", .0495, 1.99), ("D", .0490, 2.02), ("A_minus_D", .0061, .57)]),
]:
    for s, ic, t in cells:
        pair(S34, [f"/{u}/factors/{f}/{s}/"], ic, t)

chk(S34, ["still_trade"], 150, 0); chk(S34, ["/gone"], 104, 0); chk(S34, ["n_identified"], 254, 0)
chk(S34, ["sp500", "D_share_of_true_members_mean"], 99.0, 1, 100)
chk(S34, ["sp400", "D_share_of_true_members_mean"], 98.9, 1, 100)
chk(S34, ["sp400", "mean_91d_return_of_names_added_by_C"], -6.9, 1)
chk(S34, ["sp400", "mean_score_of_names_added_by_C"], 48.9, 1)
chk(S34, ["sp400", "mean_91d_return_B"], 2.9, 1); chk(S34, ["sp400", "mean_score_B"], 57.7, 1)
chk(S34, ["sp500", "returns/A/universe_mean_return"], 3.03, 2)
chk(S34, ["sp500", "returns/D/universe_mean_return"], 1.83, 2)
chk(S34, ["sp400", "returns/A/universe_mean_return"], 4.69, 2)
chk(S34, ["sector_source/finnhub"], 210, 0)
d34 = json.loads((R / S34).read_text(encoding="utf-8"))
print("gone_inside_horizon lengths (expect 79, 149):", len(d34["sp500"]["gone_inside_horizon"]), len(d34["sp400"]["gone_inside_horizon"]))

M1F = "membership_stage1.json"
chk(M1F, ["sp500/first_date/today_not_yet_members"], 80, 0); chk(M1F, ["sp500/first_date/members_missing_today"], 82, 0)
chk(M1F, ["sp400/first_date/today_not_yet_members"], 184, 0); chk(M1F, ["sp400/first_date/members_missing_today"], 184, 0)
chk(M1F, ["sp500/distinct_members_ever_missing_today"], 94, 0); chk(M1F, ["sp400/distinct_members_ever_missing_today"], 229, 0)
chk(M1F, ["sp400/log/rows_read"], 628, 0); chk(M1F, ["sp500/tolerance"], 5, 0); chk(M1F, ["sp400/tolerance"], 12, 0)
chk(M1F, ["sp500/n_dates"], 61, 0); chk(M1F, ["sp400/n_dates"], 61, 0)
dm = json.loads((R / M1F).read_text(encoding="utf-8"))
for u, n in (("sp500", 500), ("sp400", 400)):
    comp = {row["companies"] for row in dm[u]["per_date"]}
    print(f"{u} companies on every date (expect {{{n}}}):", comp, "log first:", dm[u]["log"]["first"], "outside tolerance:", dm[u]["dates_outside_tolerance"])
chk("membership_date_added_check.json", ["agreement"], 99.7, 1, 100)
chk("past_members_identity.json", ["by_status/ok"], 254, 0); chk("past_members_identity.json", ["copies"], 58, 0)
dp = json.loads((R / "past_members_pull.json").read_text(encoding="utf-8"))
print("past members pulled, no_bars, finnhub calls (expect 254, [], 254):", dp["n_names"], dp["no_bars"], dp["finnhub_calls"])
dd = json.loads((R / "delisted_price_test.json").read_text(encoding="utf-8"))
print("delisted test keys:", list(dd.keys()))
rows = dd["alpaca_and_yfinance"]
print("delisted sample: names", len(rows), "alpaca with bars", sum(1 for r in rows if r["alpaca"]["bars"] > 0),
      "yfinance with a bar on or before removal", sum(1 for r in rows if r["yfinance"]["first"] and r["yfinance"]["first"] <= r["removed"]))
for k, v in dd.items():
    if k != "alpaca_and_yfinance":
        print("  ", k, json.dumps(v)[:600])

# ---- Section 3.3 sectors
ds = json.loads((R / "sector_coverage.json").read_text(encoding="utf-8"))
for u in ("sp500", "sp400"):
    print(u, "n", ds[u]["n_tickers"], "unmatched", len(ds[u]["unmatched_industry"]), "no_industry", len(ds[u]["no_industry"]), "no_profile", len(ds[u]["no_profile"]))
chk(PT, ["B1/stored_against_fresh_sp500/stored_points"], 30027, 0); chk(PT, ["B1/stored_against_fresh_sp500/in_both"], 30027, 0)
chk(RS, ["sp500/B1_sectors_filled/rows_where_the_score_changed"], 2989, 0)
chk(RS, ["sp400/B1_sectors_filled/rows_where_the_score_changed"], 2997, 0)
print("B1 composite:", pair(RS, ["sp500/B1_sectors_filled/composite"], -.0003, -.37), pair(RS, ["sp400/B1_sectors_filled/composite"], .0003, .42))

# ---- Section 3.4 X1
for yr, vals in {"2012": (48, 58, 73, 37), "2016": (62, 81, 84, 59), "2021": (73, 92, 93, 71), "2026": (80, 98, 99, 79)}.items():
    for v in vals:
        chk(PT, [f"X1/share_computable_on_1_january/{yr}/"], v, 0, 100)
chk(PT, ["X1/names"], 1154, 0)
dx = json.loads((R / PT).read_text(encoding="utf-8"))["X1"]
print("X1 2016:", dx["share_computable_on_1_january"]["2016"])
print("X1 first period:", {k: v for k, v in dx["first_period_end_year"].items()})

# ---- Section 4.1 gates
chk("gate1.json", ["n_engine_points"], 1220, 0); chk("gate1.json", ["n_research_points"], 1220, 0)
g1 = json.loads((R / "gate1.json").read_text(encoding="utf-8")); print("gate1 passed, differing:", g1["passed"], g1["differing"], len(g1["tickers"]))
chk("gate2b_sp500.json", ["fresh/mean_ic"], .0499, 4); chk("gate2b_sp500.json", ["fresh/t_stat"], 2.05, 2); chk("gate2b_sp500.json", ["/n_points"], 30027, 0)
chk("gate2b_sp500.json", ["stored/overall/mean_ic"], .050, 3); chk("gate2b_sp500.json", ["stored/overall/t_stat"], 2.05, 2)
chk("gate2b_sp400.json", ["fresh/mean_ic"], .0148, 4); chk("gate2b_sp400.json", ["fresh/t_stat"], .73, 2)
chk("gate2b_sp400.json", ["stored/overall/mean_ic"], .015, 3); chk("gate2b_sp400.json", ["stored/overall/t_stat"], .72, 2)
chk("gate2a.json", ["stored/t_threshold"], 2.76, 2); chk("gate2a.json", ["stored/t_single"], 2.09, 2); chk("gate2a.json", ["stored/n_tickers"], 499, 0)
chk("gate2a.json", ["stored/factor_ic/valuation/t_stat"], 3.12, 2); chk("gate2a.json", ["stored/overall/t_stat"], 2.05, 2)
g2 = json.loads((R / "gate2a.json").read_text(encoding="utf-8")); print("gate2a passed:", g2["passed"])

# ---- Section 4.2 split test
chk(S1, ["splits/n_splits"], 89, 0); chk(S1, ["splits/n_names_with_a_split"], 77, 0)
d1 = json.loads((R / S1).read_text(encoding="utf-8"))
print("S1 counts sp500 A:", json.dumps(d1["sp500"]["counts"]["A"])[:1500])
print("S1 ic sp500 A keys:", list(d1["sp500"]["ic"]["A"].keys()))
for u, s, n, w in (("sp500", "A", 23362, 1706), ("sp500", "D", 23656, 1449), ("sp400", "A", 19379, 713), ("sp400", "D", 19511, 528)):
    chk(S1, [f"/{u}/counts/{s}/"], n, 0); chk(S1, [f"/{u}/counts/{s}/"], w, 0)
for u, s, f, cells in [
    ("sp500", "A", "composite", [(.0499, 2.05), (.0434, 1.85), (.0065, 2.22)]),
    ("sp500", "D", "composite", [(.0478, 1.92), (.0407, 1.69), (.0071, 2.72)]),
    ("sp500", "A", "valuation", [(.0772, 3.11), (.0553, 1.86), (.0219, 2.38)]),
    ("sp500", "D", "valuation", [(.0552, 2.10), (.0326, 1.05), (.0227, 2.78)]),
    ("sp400", "A", "composite", [(.0148, .73), (.0119, .59), (.0030, 2.55)]),
    ("sp400", "D", "composite", [(.0468, 2.47), (.0439, 2.33), (.0029, 3.16)]),
    ("sp400", "A", "valuation", [(.0551, 2.47), (.0473, 1.99), (.0077, 2.38)]),
    ("sp400", "D", "valuation", [(.0490, 2.02), (.0402, 1.57), (.0088, 2.81)]),
]:
    for ic, t in cells:
        got = pair(S1, [f"/{u}/ic/{s}/", f], ic, t)
        if (ic, t) in ((.0326, 1.05), (.0772, 3.11)):
            print("   headline cell:", got)
for v in (73.7, 37.7, 7.1, 2.8):
    chk(S1, ["sp500"], v, 1, show=True)

# ---- Section 4.3 factor tables (grid M, 21 days)
tbl = {
    "sp500": {"composite": [(.0327, 2.09), (.0274, 1.80)], "valuation": [(.0407, 2.82), (.0218, 1.17)], "growth": [(.0096, .60), (.0077, .48)],
              "profitability": [(-.0089, -.88), (-.0023, -.20)], "momentum": [(.0288, 1.06), (.0262, .94)]},
    "sp400": {"composite": [(.0075, .57), (.0226, 1.66)], "valuation": [(.0307, 2.03), (.0249, 1.48)], "growth": [(-.0084, -.54), (.0016, .11)],
              "profitability": [(-.0204, -1.84), (.0078, .72)], "momentum": [(.0148, .66), (.0141, .61)]},
}
for u, fs in tbl.items():
    for f, (plat, base) in fs.items():
        pair(FT, [f"/{u}/M_21d/platform_price/{f}/raw"], *plat)
        pair(FT, [f"/{u}/M_21d/baseline_total/{f}/raw"], *base)
pair(FT, ["/sp500/R_91d/baseline_total/composite/raw"], .0366, 1.52)
pair(FT, ["/sp400/R_91d/baseline_total/composite/raw"], .0400, 2.12)
pair(FT, ["/sp500/M_21d/baseline_total/composite/sector_neutral"], .0176, 1.37)
pair(FT, ["/sp400/M_21d/baseline_total/composite/sector_neutral"], .0159, 1.30)
print("composite minus valuation:", pair(FT, ["/sp500/M_21d/baseline_total/composite_minus_valuation"], .0056, .20),
      pair(FT, ["/sp400/M_21d/baseline_total/composite_minus_valuation"], -.0023, -.09))
print("incremental valuation:", pair(FT, ["/sp500/M_21d/baseline_total/valuation"], .0296, 2.01), pair(FT, ["/sp400/M_21d/baseline_total/valuation"], .0291, 2.07))
print("dividends:", pair(FT, ["/sp500/R_91d/paired", "valuation"], .0064, 5.63), pair(FT, ["/sp500/R_91d/paired", "composite"], -.0041, -3.97))
chk(FT, ["/sp500/M_21d/baseline_total/returns/top_minus_universe"], .33, 2); chk(FT, ["/sp400/M_21d/baseline_total/returns/top_minus_universe"], .39, 2)
chk(FT, ["/sp500/M_21d/baseline_total/bars/single"], 2.00, 2); chk(FT, ["/sp500/M_21d/baseline_total/bars/four_factors"], 2.58, 2)
chk(FT, ["/sp500/R_91d/baseline_total/bars/single"], 2.09, 2); chk(FT, ["/sp500/R_91d/baseline_total/bars/four_factors"], 2.76, 2)
dft = json.loads((R / FT).read_text(encoding="utf-8"))
for u in ("sp500", "sp400"):
    for h in ("M_63d", "M_126d", "M_252d"):
        cell = dft[u][h]["baseline_total"]
        out = []
        for f in ("composite", "valuation", "growth", "profitability", "momentum"):
            r = cell[f]["raw"]
            bar = cell["bars"]["single" if f == "composite" else "four_factors"]
            out.append(f"{f} {r['mean']:+.4f} t {r['t_stat']:+.2f} bar {bar:.2f} {'BEYOND' if abs(r['t_stat']) >= bar else 'inside'}")
        print(u, h, "; ".join(out))
RP = "return_panel.json"
chk(RP, ["M_sp500/mean_names_A"], 492, 0); chk(RP, ["M_sp500/mean_names_D"], 499, 0)
chk(RP, ["M_sp400/mean_names_A"], 393, 0); chk(RP, ["M_sp400/mean_names_D"], 396, 0)
chk(RP, ["M_sp500/months_with_21d"], 60, 0); chk(RP, ["M_sp400/months_with_21d"], 60, 0)

# ---- Section 4.4 M1
chk(PT, ["M1/common_months"], 58, 0)
dpt = json.loads((R / PT).read_text(encoding="utf-8"))
print("M1 platform:", json.dumps(dpt["M1"]["platform"])[:1400])
print("M1 baseline gap:", json.dumps(dpt["M1"]["baseline"]["sp500_minus_sp400_all"])[:500])
for v in (.0298, .0071, .0348, .0080):
    chk(PT, ["M1/platform"], v, 4)
pair(PT, ["M1/platform/sp500_minus_sp400_all"], .0227, 1.90); pair(PT, ["M1/platform/sp500_minus_sp400_restricted"], .0267, 2.04)
chk(PT, ["M1/baseline/sp500/"], .0244, 4); chk(PT, ["M1/baseline/sp400/"], .0232, 4); pair(PT, ["M1/baseline/sp500_minus_sp400_all"], .0012, .10)

# ---- Section 4.5
print("S1 A count keys sp500:", list(d1["sp500"]["counts"]["A"].keys()))
# The file stores counts. Check each count the report quotes, then show the
# share the report states beside it (a plain ratio of two stored counts).
for u, (rn, rm, en, em, sn, sm, names), stated in (
    ("sp500", (24226, 28844, 1139, 28667, 3111, 23362, 101), (84.0, 4.0, 13.3)),
    ("sp400", (18390, 22168, 320, 22435, 2868, 19468, 89), (83.0, 1.4, 14.7)),
):
    c = f"/{u}/counts/A"
    chk(S1, [c, "ttm_gap/revenue/not_consecutive"], rn, 0); chk(S1, [c, "ttm_gap/revenue/made"], rm, 0)
    chk(S1, [c, "eps_growth_across_a_split"], en, 0); chk(S1, [c, "eps_growth_made"], em, 0)
    chk(S1, [c, "input_age/shares/older_than_400_days"], sn, 0); chk(S1, [c, "input_age/shares/with_a_fact"], sm, 0)
    chk(S1, [c, "input_age/shares/names_older_than_400_days"], names, 0)
    got = (round(100 * rn / rm, 1), round(100 * en / em, 1), round(100 * sn / sm, 1))
    N += 1
    if got != stated:
        FAILS.append((S1, u, "shares", got, stated))
    print(u, "shares from stored counts:", got, "report states:", stated, "ok" if got == stated else "FAIL")
chk(RS, ["sp500/S3_fourth_quarters/rows_where_the_score_changed"], 26202, 0)
chk(RS, ["sp500/S3_fourth_quarters/mean_abs_score_change_where_changed"], 5.2, 1)
pair(RS, ["sp500/S3_fourth_quarters/composite"], -.0037, -.75); pair(RS, ["sp400/S3_fourth_quarters/composite"], .0014, .29)
pair(RS, ["sp500/S2_eps_one_basis/composite"], .0005, .57); pair(RS, ["sp400/S2_eps_one_basis/composite"], .0003, .61)
pair(RS, ["sp500/T1_generic_curves/composite"], .0041, .95); pair(RS, ["sp400/T1_generic_curves/composite"], .0020, .62)
print("X1 shares tag:", dx["first_period_end_year"]["shares"])

# ---- Sections 4.7 to 4.10
c1 = dpt["C1"]["sp500"]["R_91d_baseline"]; print("C1 sp500 baseline:", json.dumps(c1)[:1500])
print("C1 sp500 platform:", json.dumps(dpt["C1"]["sp500"]["R_91d_platform"])[:700])
print("C1 sp400 baseline:", json.dumps(dpt["C1"]["sp400"]["R_91d_baseline"])[:900])
chk(PT, ["L1/filings"], 23343, 0); chk(PT, ["L1/names_with_filings_in_the_window"], 1148, 0); chk(PT, ["L1/share_after_the_close"], 59.6, 1, 100)
print("L1:", {k: v for k, v in dpt["L1"].items()})
chk(PT, ["H1/n_10/share_with_at_least_one_of_four_flipped"], 81.5, 1, 100); chk(PT, ["H1/n_10/share_with_at_least_three_of_four_flipped"], 8.0, 1, 100)
chk(PT, ["P1/sp500/rank_correlation"], .985, 3); chk(PT, ["P1/sp400/rank_correlation"], .986, 3)
chk(PT, ["P1/sp500/top_15_overlap"], 12, 0); chk(PT, ["P1/sp400/top_15_overlap"], 12, 0)
chk(PT, ["P1/sp500/at_75_or_more_six_factor"], 11, 0); chk(PT, ["P1/sp500/at_75_or_more_four_factor"], 45, 0)

# ---- Section 5
fe = json.loads((R / "feature_usage_evidence.json").read_text(encoding="utf-8"))["results"]
db = fe["database_size"]["rows"][0]["bytes"]; news = [r for r in fe["table_sizes"]["rows"] if r["table_name"] == "news_cache"][0]["bytes"]
print("database MB (expect 363.0):", round(db / 1024 ** 2, 1), "news_cache MB (expect 61.1):", round(news / 1024 ** 2, 1))
print("accounts (expect 4 accounts, 1 active user):", fe["users_by_role"]["rows"])
po = json.loads((R / "feature_usage_paper_orders.json").read_text(encoding="utf-8")); print("paper orders:", po["orders"], po["last_order"])
gh = json.loads((R / "gh_runs_summary.json").read_text(encoding="utf-8")); print("creator scans:", gh["creator-signals"]["runs"], gh["creator-signals"]["by_conclusion"])

# ---- Section 6
names = {"golden_cross": (-3.00, .41, -11.5), "score_threshold": (-5.98, -2.57, -14.7), "top_decile_long": (-6.52, -3.11, -13.7),
         "composite_rebalance": (-13.43, -10.02, -24.5), "creator_conviction": (-14.46, -11.05, -28.6)}
for s, (ret, vs, dd_) in names.items():
    chk(BL, [f"strategies/{s}/returns/bot_from_funding"], ret, 2, 100)
    chk(BL, [f"strategies/{s}/returns/bot_minus_spy_total"], vs, 2, 100)
    chk(BL, [f"strategies/{s}/risk/max_drawdown"], dd_, 1, 100)
    chk(BL, [f"strategies/{s}/returns/sessions"], 65, 0)
chk(BL, ["golden_cross/returns/spy_total_same_sessions"], -3.41, 2, 100)
chk(BL, ["queued_for_the_open/n"], 224, 0); chk(BL, ["queued_for_the_open/mean_bps"], 17.9, 1); chk(BL, ["queued_for_the_open/median_bps"], 2.0, 1)
chk(BL, ["within_60s/mean_bps"], 7.2, 1); chk(BL, ["later_than_60s/mean_bps"], 32.0, 1)
bl = json.loads((R / BL).read_text(encoding="utf-8"))
print("sharpe_se:", {s: round(v["risk"]["sharpe_se"], 2) for s, v in bl["strategies"].items()})
print("golden cross ledger and fills:", bl["strategies"]["golden_cross"]["ledger"], bl["strategies"]["golden_cross"]["decisions"]["by_status"])
dc = json.loads((R / "bot_decision_check.json").read_text(encoding="utf-8"))
print("decision check:", {k: (v["runs_checked"], v["runs_matching"]) for k, v in dc.items() if isinstance(v, dict)}, "not replayed:", dc["not_replayed"])
pc = json.loads((R / "bot_path_check.json").read_text(encoding="utf-8"))
print("path check largest gap %:", {k: round(v["largest_abs_gap"] * 100, 3) for k, v in pc.items()}, {k: v["within_tolerance"] for k, v in pc.items()})
GC = "bt_golden_cross.json"
chk(GC, ["runs/10bp/growth_per_year"], 9.21, 2, 100); chk(GC, ["runs/10bp/spy_growth_per_year"], 10.68, 2, 100)
chk(GC, ["runs/10bp/max_drawdown"], -32.3, 1, 100); chk(GC, ["runs/10bp/spy_max_drawdown"], -55.2, 1, 100); chk(GC, ["runs/10bp/round_trips"], 16, 0)
sb = json.loads((R / "bt_score_bots.json").read_text(encoding="utf-8"))
print("score bots: spy", round(sb["spy"]["growth_per_year"] * 100, 1), "runs", sb["n_runs_counted"], sb["schedule"])
r0 = sb["runs"][0]["10bp"]; print("run 10bp keys:", list(r0.keys()))
plat, corr = {}, {}
for r in sb["runs"]:
    key = (r["strategy"], r["universe"], r["thresholds"])
    (plat if r["scores"] == "platform" else corr)[key] = r["10bp"]
gk = "growth_per_year"
print("platform growth range:", round(min(v[gk] for v in plat.values()) * 100, 1), round(max(v[gk] for v in plat.values()) * 100, 1))
print("corrected growth range:", round(min(v[gk] for v in corr.values()) * 100, 1), round(max(v[gk] for v in corr.values()) * 100, 1))
print("corrected lower in pairs:", sum(1 for k in plat if corr[k][gk] < plat[k][gk]), "of", len(plat))
dsr_key = [k for k in r0 if "deflated" in k.lower()]
print("deflated keys:", dsr_key)
if dsr_key:
    print("max DSR platform, corrected:", round(max(v[dsr_key[0]] for v in plat.values()), 2), round(max(v[dsr_key[0]] for v in corr.values()), 2))
cr = json.loads((R / "bt_creator.json").read_text(encoding="utf-8"))["runs"]["10bp"]
print("creator:", round(cr["return"] * 100, 1), round(cr["spy_total_return"] * 100, 1), cr["first_session"], cr["last_session"])

# ---- Section 7
sn = json.loads((R / "snapshot_sizes.json").read_text(encoding="utf-8"))
print("snapshot:", sn["leaderboards"]["rows_per_week"], [w for w in sn["headlines"]["rows_by_week_published"] if w["week"] == "2026-11-23"])

# ---- Section 3.6
pp = json.loads((R / "prod_price_cache_check.json").read_text(encoding="utf-8"))
print("prod price check keys:", list(pp.keys()))
print("cliff artifact tickers:", sorted({c["ticker"] for c in pp["cliff_artifacts"]}))
for k, v in pp.items():
    if k not in ("cliff_artifacts", "production"):
        print("  ", k, json.dumps(v)[:400])
g5 = json.loads((R / "gate2b_sp500.json").read_text(encoding="utf-8"))["against_stored_points"]
print("names with changed scores:", g5["names_with_most_changed_dates"])

# ---- corrections made after the first run
G5 = "gate2b_sp500.json"
chk(G5, ["against_stored_points/names_with_any_changed_score"], 6, 0)
chk(G5, ["against_stored_points/score_max_abs_difference"], 27.2, 1)
for tk, n in (("KO", 56), ("MSFT", 56), ("VEEV", 38), ("PLTR", 33), ("DD", 9), ("SNDK", 5)):
    chk(G5, [f"names_with_most_changed_dates/{tk}"], n, 0)
gaps = {g["ticker"]: int(g["gap_days"]) for g in pp["gap_tickers_in_universes"]}
N += 1
if gaps != {"KO": 181, "MSFT": 181, "PLTR": 122, "VEEV": 122}:
    FAILS.append(("prod_price_cache_check.json", "gaps", gaps))
print("gap days:", gaps)
arte = sorted((c["ticker"], c["date"]) for c in pp["cliff_artifacts"])
print("cliff artifact rows:", arte)
N += 1
if sorted({t for t, _ in arte}) != ["BIIB", "CCL", "DD", "KLAC", "SNDK"]:
    FAILS.append(("prod_price_cache_check.json", "cliff tickers", arte))
pair(FT, ["/sp500/M_21d/baseline_total/profitability/raw"], -.0023, -.20)
pair(FT, ["/sp400/M_21d/baseline_total/profitability/raw"], .0078, .72)
facs = ("composite", "valuation", "growth", "profitability", "momentum")
differ = [f for f in facs if (dft["sp500"]["M_21d"]["baseline_total"][f]["raw"]["mean"] > 0) != (dft["sp400"]["M_21d"]["baseline_total"][f]["raw"]["mean"] > 0)]
print("baseline factors whose sign differs between indexes:", differ)
N += 1
if differ != ["profitability"]:
    FAILS.append(("factor_tables.json", "sign differs", differ))
yf = {r["ticker"]: (r["yfinance"]["bars"], r["yfinance"]["first"], r["removed"]) for r in rows}
print("yfinance rows with any bars:", {k: v for k, v in yf.items() if v[0]}, "| no bars:", sum(1 for v in yf.values() if not v[0]))

# ---- the 2016-2020 source test (decision 3)
st = json.loads((R / "delisted_price_test_2016_2020.json").read_text(encoding="utf-8"))
sm = json.loads((R / "delisted_sample_2016_2020.json").read_text(encoding="utf-8"))
report_rows = {  # ticker: (removed, first bar, last bar) as the report's table states them
    "NBL": ("2020-10-12", "2016-01-04", "2020-10-02"), "ETFC": ("2020-10-07", "2016-01-04", "2020-10-01"),
    "AGN": ("2020-05-12", "2016-01-04", "2020-05-08"), "PCG": ("2019-01-18", "2016-01-04", "2026-12-02"),
    "TCO": ("2020-12-29", "2016-01-04", "2020-12-28"), "DNKN": ("2020-12-21", "2016-01-04", "2020-12-14"),
    "DLPH": ("2020-10-07", "2017-12-05", "2020-10-01"), "SCOR": ("2017-02-13", "2016-01-04", "2017-02-07"),
}
got_rows = {r["ticker"]: (r["removed"], r["asked_while_it_still_traded"]["first"], r["asked_while_it_still_traded"]["last"]) for r in st["rows"]}
longest = {r["ticker"]: r["alpaca"]["bars"] for r in st["rows"]}
traded = {r["ticker"]: r["asked_while_it_still_traded"]["bars"] for r in st["rows"]}
second = st["summary"]["second_reading_added_after_the_answers"]
facts = {
    "table rows": got_rows == report_rows,
    "8 sampled, 8 covered, passed": (st["summary"]["sample"], st["summary"]["covered"], st["summary"]["passed"]) == (8, 8, True),
    "second reading 8 covered": second["covered"] == 8 and second["not_covered"] == [],
    "24 calls": st["alpaca_calls"] == 24,
    "DLPH 1196 vs 711": (longest["DLPH"], traded["DLPH"]) == (1196, 711),
    "SCOR 2745 vs 277": (longest["SCOR"], traded["SCOR"]) == (2745, 277),
    "different series for DLPH and SCOR only": second["names_where_the_longest_answer_was_a_different_series"] == ["DLPH", "SCOR"],
    "earliest first bar 4 Jan 2016": second["earliest_first_bar"] == "2016-01-04",
    "sample fixed before prices": sm["prices_asked_before_this_file_was_written"] is False,
    "one failure per index": all(len(sm["indexes"][i]["sample"]["failed or delisted"]) == 1 for i in ("sp500", "sp400")),
    "three takeovers per index": all(len(sm["indexes"][i]["sample"]["taken over or merged"]) == 3 for i in ("sp500", "sp400")),
    "rule gives the first test's sample": all(sm["rule_gives_the_first_tests_sample"][i]["same"] for i in ("sp500", "sp400")),
    "sample file made before the answers": sm["made_at_utc"] < st["asked_at_utc"],
}
for name, ok in facts.items():
    N += 1
    if not ok:
        FAILS.append(("delisted_price_test_2016_2020.json", name))
    print("source test |", name, "|", "ok" if ok else "FAIL")

# ---- decision 4: the identity re-check and the earliest leavers
from datetime import date as _d
pc = json.loads((R / "past_members_series_check.json").read_text(encoding="utf-8"))
ps = pc["summary"]; prow = {r["key"]: r for r in pc["rows"]}
padded = {k: r["saved"]["padded_bars"] for k, r in prow.items() if r["saved"]["verdict"] == "padded"}
spliced = sorted(k for k, r in prow.items() if r["saved"]["verdict"] == "spliced")
not_own = [r for r in pc["rows"] if r["saved"]["verdict"] != "own"]
same_again = [r["key"] for r in not_own if all(r["asked_again"].get(f) == r["saved"].get(f) for f in ("bars", "first", "last", "last_traded", "verdict"))]
info_bars = json.loads(Path("research/data/raw/alpaca/past_members/INFO.json").read_text(encoding="utf-8"))["rows"]
info_traded_after = [r["date"] for r in info_bars if r["date"] > "2022-02-25" and r["volume"]]
copies = sorted(_d(int(f.stem[:4]), int(f.stem[4:6]), int(f.stem[6:])) for f in Path("research/data/raw/sec_ticker_history").glob("2*.json"))
gaps_ = [(b - a).days for a, b in zip(copies, copies[1:])]
al = ps["alpaca_asset_list"]
el = json.loads((R / "delisted_price_test_2016_2018_earliest.json").read_text(encoding="utf-8"))
erow = {r["ticker"]: r for r in el["rows"]}
i8 = json.loads((R / "delisted_price_test_2016_2020.json").read_text(encoding="utf-8"))["summary"]["identity_rule"]
facts = {
    "254 names: 235 own, 11 padded, 8 spliced": (ps["names"], ps["saved_series_by_verdict"]) == (254, {"own": 235, "padded": 11, "spliced": 8}),
    "58 SEC copies 3 Jan 2021 to 1 Nov 2026": (pc["sec_copies"], pc["sec_first_copy"], pc["sec_last_copy"]) == (58, "2021-01-03", "2026-11-01"),
    "copies 9 to 109 days apart": (min(gaps_), max(gaps_)) == (9, 109),
    "nine padded names have one bar; SBNY 509; WW 33": (sum(1 for v in padded.values() if v == 1), padded["SBNY"], padded["WW"]) == (9, 509, 33),
    "the 8 flagged names": spliced == sorted(["INFO", "SPWR", "HR@2022-07-21", "WRK", "NAVI", "AZPN", "QDEL", "RCM"]),
    "INFO foreign from 10 Oct 2024, 955 days": (prow["INFO"]["saved"]["first_foreign_bar"], prow["INFO"]["saved"]["days_after_last_member_date"]) == ("2024-10-10", 955),
    "INFO no traded bar between 25 Feb 2022 and 10 Oct 2024": info_traded_after[0] == "2024-10-10",
    "INFO asked again: own, 326 bars to 25 Feb 2022": (prow["INFO"]["asked_again"]["verdict"], prow["INFO"]["asked_again"]["bars"], prow["INFO"]["asked_again"]["last"]) == ("own", 326, "2022-02-25"),
    "SPWR from 22 Apr 2025, 674 days": (prow["SPWR"]["saved"]["first_foreign_bar"], prow["SPWR"]["saved"]["days_after_last_member_date"]) == ("2025-04-22", 674),
    "HR removed 21 Jul 2022, 28 days after last member date; rule dates it 4 Oct 2022": (prow["HR@2022-07-21"]["removed"], (_d(2022, 7, 21) - _d.fromisoformat(prow["HR@2022-07-21"]["last_member"])).days, prow["HR@2022-07-21"]["saved"]["first_foreign_bar"]) == ("2022-07-21", 28, "2022-10-04"),
    "WRK last member 17 Jun 2024, 21 days before 8 Jul 2024": (_d(2024, 7, 8) - _d.fromisoformat(prow["WRK"]["last_member"])).days == 21,
    "NAVI 20 bars after the newest copy, 1233 days": (prow["NAVI"]["saved"]["traded_after_listing"], prow["NAVI"]["sec_listed"]["absent_after"], prow["NAVI"]["saved"]["days_after_last_member_date"]) == (20, "2026-11-01", 1233),
    "AZPN, QDEL, RCM 394 bars before": [prow[k]["saved"]["traded_before_listing"] for k in ("AZPN", "QDEL", "RCM")] == [394, 394, 394],
    "19 asked again; 18 the same as saved; 1 own": (ps["asked_again"]["names"], len(same_again), ps["asked_again"]["by_verdict"].get("own")) == (19, 18, 1),
    "four asked after the last trade": ps["asked_after_the_last_trade"] == 4,
    "asset list: no date field, 85 of 254 without a record": (al["has_a_date_field"], al["past_members_with_no_record"], al["past_members"]) == (False, 85, 254),
    "INFO symbol is a Harbor fund today; NAVI is Navient Holdings": "Harbor" in al["records_for_the_names_not_found_to_be_own"]["INFO"][0]["name"] and "Navient Holdings" in al["records_for_the_names_not_found_to_be_own"]["NAVI"][0]["name"],
    "earliest: 6 asked, 5 covered, ACE not, 7 calls": (el["summary"]["sample"], el["summary"]["covered"], [x.split(" ")[0] for x in el["summary"]["not_covered"]], el["alpaca_calls"]) == (6, 5, ["ACE"], 7),
    "earliest table": {k: (r["removed"], r["identity_rule"]["first"], r["identity_rule"]["last"], r["identity_rule"]["bars_before_removal"]) for k, r in erow.items()} == {
        "FOSL": ("2016-01-05", "2016-01-04", "2026-12-02", 1), "ACE": ("2016-01-19", "2016-01-04", "2026-12-02", 10),
        "PCP": ("2016-02-01", "2016-01-04", "2016-01-29", 19), "TW": ("2016-01-05", "2016-01-04", "2016-01-04", 1),
        "ATW": ("2016-01-19", "2016-01-04", "2017-10-05", 10), "EXR": ("2016-01-19", "2016-01-04", "2026-12-02", 10)},
    "five of six asked as of one day only": sum(1 for r in el["rows"] if len(r["every_answer"]) == 1) == 5,
    "first test under the identity rule: 8 covered": (i8["covered"], i8["passed"]) == (8, True),
}
for name, ok in facts.items():
    N += 1
    if not ok:
        FAILS.append(("decision 4", name))
    print("decision 4 |", name, "|", "ok" if ok else "FAIL")

# ---- decision 4 continued: the replacement sample and the splice measurement
rs = json.loads((R / "delisted_price_test_2017_2018_members_through_2016.json").read_text(encoding="utf-8"))
rsm = json.loads((R / "delisted_sample_2017_2018_members_through_2016.json").read_text(encoding="utf-8"))
rrow = {r["ticker"]: r for r in rs["rows"]}
se = json.loads((R / "splice_effect.json").read_text(encoding="utf-8"))
u5, u4 = se["universes"]["sp500"], se["universes"]["sp400"]

def ict(u, cell, name, version, kind="raw"):
    v = u["factor_tables"][cell][name][kind][version]
    return (round(v["mean"], 4), round(v["t_stat"], 2))

def surv(u, name, s_, version):
    v = u["survivorship_grid_R"][name][s_][version]
    return (round(v["mean"], 4), round(v["t_stat"], 2))

def row_R(u, key, day):
    r = next(x for x in u["rows_changed"]["two"]["survivorship_grid_R"] if x["key"] == key and x["date"] == day)
    return (r["saved"], r["now"])

hr21 = next(x for x in u4["rows_changed"]["two"]["panels"] if x["date"] == "2022-06-30" and x["column"] == "fwd_21d_total")
def touched(u, grid):
    return len({x["date"] for x in u["rows_changed"]["two"]["panels"] if x["grid"] == grid})
flag_only = [x for u in (u5, u4) for x in u["rows_changed"]["ended"]["survivorship_grid_R"] if x["saved"] == x["now"]]
facts = {
    "replacement: 6 asked, 6 covered, 12 calls, all from 4 Jan 2016": (rs["summary"]["sample"], rs["summary"]["covered"], rs["alpaca_calls"], rs["summary"]["first_bars"]) == (6, 6, 12, ["2016-01-04"]),
    "replacement table": {k: (r["removed"], r["identity_rule"]["last"], r["identity_rule"]["bars_before_removal"], r["exit"]) for k, r in rrow.items()} == {
        "STJ": ("2017-01-05", "2017-01-04", 254, "taken over or merged"), "SE": ("2017-02-28", "2017-02-24", 289, "taken over or merged"),
        "PBI": ("2017-03-01", "2026-12-02", 291, "other reason"), "IDXX": ("2017-01-04", "2026-12-02", 253, "other reason"),
        "TGI": ("2017-02-02", "2025-07-24", 273, "other reason"), "ISIL": ("2017-02-28", "2017-02-23", 288, "taken over or merged")},
    "replacement: two answers each, one series": all(len(r["every_answer"]) == 2 and r["identity_rule"]["one_series"] for r in rs["rows"]),
    "49 of 52 and 83 of 103 qualify": [(rsm["indexes"][i]["of_which_members_through_2016"], rsm["indexes"][i]["removals_in_the_dates"]) for i in ("sp500", "sp400")] == [(49, 52), (83, 103)],
    "replacement sample fixed before prices": rsm["made_at_utc"] < rs["asked_at_utc"],
    "stored results reproduced in both indexes": u5["reproduces_the_stored_results"] and u4["reproduces_the_stored_results"],
    "HR ended 20 Jul 2022, WRK 5 Jul 2024": (se["series_ended"]["HR@2022-07-21"]["last_own_bar"], se["series_ended"]["WRK"]["last_own_bar"]) == ("2022-07-20", "2024-07-05"),
    "3 rows on the 30-day grid and 12 monthly, each": (len(u5["rows_changed"]["two"]["survivorship_grid_R"]), len(u4["rows_changed"]["two"]["survivorship_grid_R"]), touched(u5, "M"), touched(u4, "M")) == (3, 3, 12, 12),
    "WRK rows": (row_R(u5, "WRK", "2024-05-18"), row_R(u5, "WRK", "2024-06-17")) == ((-18.95, -2.7), (-6.52, 3.04)),
    "HR rows": (row_R(u4, "HR@2022-07-21", "2022-06-23"), round(hr21["saved"], 1), round(hr21["now"], 1)) == ((-15.65, -8.2), 17.5, -11.0),
    "sp500 monthly composite, valuation": (ict(u5, "M_21d/baseline_total", "composite", "saved"), ict(u5, "M_21d/baseline_total", "composite", "two"), ict(u5, "M_21d/baseline_total", "valuation", "saved"), ict(u5, "M_21d/baseline_total", "valuation", "two")) == ((.0274, 1.80), (.0274, 1.80), (.0218, 1.17), (.0219, 1.17)),
    "sp400 monthly composite, valuation": (ict(u4, "M_21d/baseline_total", "composite", "saved"), ict(u4, "M_21d/baseline_total", "composite", "two"), ict(u4, "M_21d/baseline_total", "valuation", "saved"), ict(u4, "M_21d/baseline_total", "valuation", "two")) == ((.0226, 1.66), (.0228, 1.67), (.0249, 1.48), (.0251, 1.49)),
    "91-day composites": (ict(u5, "R_91d/baseline_total", "composite", "saved"), ict(u5, "R_91d/baseline_total", "composite", "two"), ict(u4, "R_91d/baseline_total", "composite", "saved"), ict(u4, "R_91d/baseline_total", "composite", "two")) == ((.0366, 1.52), (.0366, 1.52), (.0400, 2.12), (.0404, 2.14)),
    "survivorship set D": (surv(u5, "composite", "D", "saved"), surv(u5, "composite", "D", "two"), surv(u5, "valuation", "D", "saved"), surv(u5, "valuation", "D", "two"), surv(u4, "composite", "D", "saved"), surv(u4, "composite", "D", "two")) == ((.0478, 1.92), (.0478, 1.92), (.0552, 2.10), (.0554, 2.11), (.0468, 2.47), (.0468, 2.47)),
    "survivorship set C": (surv(u5, "composite", "C", "saved"), surv(u5, "composite", "C", "two"), surv(u4, "composite", "C", "saved"), surv(u4, "composite", "C", "two")) == ((.0491, 1.95), (.0495, 1.97), (.0437, 2.19), (.0434, 2.17)),
    "220 numbers each; largest IC move 0.0004 and 0.0005; t 0.19 and 0.10": [(u["largest_move"]["two"]["numbers_compared"], round(u["largest_move"]["two"]["ic"], 4), round(u["largest_move"]["two"]["t"], 2)) for u in (u5, u4)] == [(220, .0004, .19), (220, .0005, .10)],
    "survivorship table alone moves no IC by more than 0.0005": max(abs(bv["two"]["mean"] - bv["saved"]["mean"]) for u in (u5, u4) for by_set in u["survivorship_grid_R"].values() for bv in by_set.values()) <= .0005,
    "no number changes side of its bar, either version": all(u["changes_side_of_its_bar"][v] == [] for u in (u5, u4) for v in ("two", "ended")),
    "padding changed no return: same panel values as the two; 7 flag-only rows (INFO, SBNY, NATI)": (all(len(u["rows_changed"]["ended"]["panels"]) == len(u["rows_changed"]["two"]["panels"]) for u in (u5, u4)), len(flag_only), sorted({x["key"] for x in flag_only})) == (True, 7, ["INFO", "NATI", "SBNY"]),
    "column C loses HR, WRK, INFO and SPWR (and NAVI in the third version)": [(u["survivorship_counts"]["saved"]["names_C_adds_to_B"], u["survivorship_counts"]["two"]["names_C_adds_to_B"], u["survivorship_counts"]["ended"]["names_C_adds_to_B"]) for u in (u5, u4)] == [(36, 35, 34), (119, 118, 116)],
    "third version also ends INFO, SPWR, NAVI": {"INFO", "SPWR", "NAVI"} <= set(se["also_ended_in_the_third_version"]),
}
for name, ok in facts.items():
    N += 1
    if not ok:
        FAILS.append(("decision 4b", name))
    print("decision 4b |", name, "|", "ok" if ok else "FAIL")

# ---- decision 5: column C corrected; the Finnhub check
cc = json.loads((R / "survivorship_column_c.json").read_text(encoding="utf-8"))
fp = json.loads((R / "finnhub_pull_check.json").read_text(encoding="utf-8"))
def colc(u, name, which):
    v = cc["universes"][u]["column_C"][name][which]
    return (round(v["mean"], 4), round(v["t_stat"], 2))
def stage(u, key, which, dec):
    return round(cc["universes"][u]["stage_figures"][key][which], dec)
report_text = Path("research/reports/00-audit.md").read_text(encoding="utf-8")
facts = {
    "column C before": [colc("sp500", "composite", "stored"), colc("sp500", "valuation", "stored"), colc("sp400", "composite", "stored"), colc("sp400", "valuation", "stored")] == [(.0491, 1.95), (.0584, 2.23), (.0437, 2.19), (.0495, 1.99)],
    "column C after": [colc("sp500", "composite", "now"), colc("sp500", "valuation", "now"), colc("sp400", "composite", "now"), colc("sp400", "valuation", "now")] == [(.0494, 1.95), (.0587, 2.26), (.0427, 2.13), (.0483, 1.95)],
    "the report's table row holds the corrected C": "| S&P 400 composite | +0.0148 (0.73) | +0.0144 (0.71) | +0.0427 (2.13) | +0.0468 (2.47) | -0.0320 (-3.11) |" in report_text and "| S&P 500 valuation | +0.0772 (3.11) | +0.0664 (2.57) | +0.0587 (2.26) | +0.0552 (2.10) | +0.0220 (3.48) |" in report_text,
    "A, B and D unchanged in both": all(cc["universes"][u]["columns_A_B_D_unchanged"] for u in ("sp500", "sp400")),
    "the four taken out": (cc["universes"]["sp500"]["taken_out"], cc["universes"]["sp400"]["taken_out"]) == (["INFO", "WRK"], ["HR@2022-07-21", "SPWR"]),
    "sp400 added by C: -6.91 -> -6.88, score 48.9 -> 49.0, 53 a date": (stage("sp400", "mean_91d_return_of_names_added_by_C", "stored", 2), stage("sp400", "mean_91d_return_of_names_added_by_C", "now", 2), stage("sp400", "mean_score_of_names_added_by_C", "stored", 1), stage("sp400", "mean_score_of_names_added_by_C", "now", 1), stage("sp400", "mean_names_added_by_C", "stored", 0), stage("sp400", "mean_names_added_by_C", "now", 0)) == (-6.91, -6.88, 48.9, 49.0, 53, 53),
    "sp500 added by C: -6.14 -> -6.24, score 49.2 -> 49.3, 21 a date": (stage("sp500", "mean_91d_return_of_names_added_by_C", "stored", 2), stage("sp500", "mean_91d_return_of_names_added_by_C", "now", 2), stage("sp500", "mean_score_of_names_added_by_C", "stored", 1), stage("sp500", "mean_score_of_names_added_by_C", "now", 1), stage("sp500", "mean_names_added_by_C", "stored", 0), stage("sp500", "mean_names_added_by_C", "now", 0)) == (-6.14, -6.24, 49.2, 49.3, 21, 21),
    "B unchanged at +2.9 and 57.7": (stage("sp400", "mean_91d_return_B", "now", 1), stage("sp400", "mean_score_B", "now", 1)) == (2.9, 57.7),
    "still trading 150 -> 146, gone 104 -> 108": (cc["past_members_counted_as_still_trading"], cc["past_members_counted_as_gone"]) == ({"stored": 150, "now": 146}, {"stored": 104, "now": 108}),
    "pull 08:36:20 to 08:57:02 UTC, 254 calls, 20.7 min, 12.3 a minute, 0 errors": (fp["pull"]["first_profile_written_utc"][11:19], fp["pull"]["last_profile_written_utc"][11:19], fp["pull"]["profiles"], fp["pull"]["minutes"], fp["pull"]["calls_a_minute"], fp["pull"]["errors_recorded_by_the_pull"]) == ("08:36:20", "08:57:02", 254, 20.7, 12.3, 0),
    "15 jobs, none during the pull": (fp["jobs_looked_at"], fp["jobs_running_during_the_pull"]) == (15, []),
    "last before 06:01:29, next 09:38:56 (schedule backup, 9 s)": (fp["last_job_before"]["finished_utc"], fp["first_job_after"]["began_utc"], fp["first_job_after"]["finished_utc"], fp["first_job_after"]["event"]) == ("2026-12-02T06:01:29Z", "2026-12-02T09:38:56Z", "2026-12-02T09:39:05Z", "schedule"),
    "no Finnhub rate-limit or error line": (fp["jobs_with_a_finnhub_rate_limit_line"], fp["jobs_with_a_finnhub_error_line"]) == ([], []),
    "the only rate-limit lines are the HF Hub warning": len(fp["rate_limit_lines_not_about_finnhub"]) == 1 and "HF Hub" in fp["rate_limit_lines_not_about_finnhub"][0],
}
for name, ok in facts.items():
    N += 1
    if not ok:
        FAILS.append(("decision 5", name))
    print("decision 5 |", name, "|", "ok" if ok else "FAIL")

# ---- Decision 7 (the feature labels, row 38, the demo-value column)
from collections import Counter

fa_text = (R / "feature_usage_audit.md").read_text(encoding="utf-8")
fa_table = fa_text[fa_text.index("## The table"):fa_text.index("## Notes on the labels")]
rows7 = {}
for line in fa_table.splitlines():
    cells = [c.strip() for c in line.split("|")]
    if len(cells) == 9 and cells[1].isdigit():
        rows7[int(cells[1])] = (cells[6], cells[7].split(".")[0])
labels7 = Counter(v[0] for v in rows7.values())
demo7 = Counter(v[1] for v in rows7.values())
rn = json.loads((R / "raw_numbers_parts.json").read_text(encoding="utf-8"))
auth_text = Path("engine/auth.py").read_text(encoding="utf-8")
# The audit read the code as it stood at its base commit. Three more pages were
# opened to the guest demo that evening, so the audit's "five pages" is checked
# against the audited code and today's set is checked separately.
import ast as _ast
import subprocess as _subprocess

_AUDITED = "c6893a8"
_FIVE = {"main", "portfolio", "health", "backtest", "chat"}
_audited_auth = _subprocess.run(["git", "show", f"{_AUDITED}:engine/auth.py"], capture_output=True, text=True,
                                encoding="utf-8", check=True).stdout


def _guest_pages(source: str) -> set:
    line = next(l for l in source.split(chr(10)) if l.startswith("GUEST_PAGES = "))
    return set(_ast.literal_eval(line.split("=", 1)[1].strip()))


fund = [r for r in fe["table_sizes"]["rows"] if r["table_name"] == "fundamentals_cache"][0]["bytes"]
vic = [r for r in fe["api_cache_families"]["rows"] if r["family"] == "validation_ic"][0]
quoted7 = [
    "38 rows labelled:** KEEP 16, MEASURE-FIRST 11, SIMPLIFY 5, CUT 3, MERGE 3",
    "51.9 MB on disk, 14% of the database, for 997 names",
    "157.3 KB a name", "3.4 KB", "97.9% of each record: 153.1 MB of 156.5 MB",
    "High 7, Medium 7,", "Low 9, None 15",
    "five pages (Dashboard, Holdings, Health,",
    "the 6 tickers whose result was run",
]
facts7 = {
    "38 rows, numbered 1 to 38": sorted(rows7) == list(range(1, 39)),
    "labels: KEEP 16, MEASURE-FIRST 11, SIMPLIFY 5, CUT 3, MERGE 3": dict(labels7) == {"KEEP": 16, "MEASURE-FIRST": 11, "SIMPLIFY": 5, "CUT": 3, "MERGE": 3},
    "before row 38: 37 rows, MEASURE-FIRST 10": Counter(v[0] for k, v in rows7.items() if k != 38)["MEASURE-FIRST"] == 10,
    "row 38 is MEASURE-FIRST; rows 9, 11 and 20 are CUT": rows7[38][0] == "MEASURE-FIRST" and sorted(k for k, v in rows7.items() if v[0] == "CUT") == [9, 11, 20],
    "demo value: High 7, Medium 7, Low 9, None 15": dict(demo7) == {"High": 7, "Medium": 7, "Low": 9, "None": 15},
    "the seven High rows": sorted(k for k, v in rows7.items() if v[1] == "High") == [1, 3, 4, 12, 23, 27, 28],
    "the guest demo opened five pages in the code as audited": _guest_pages(_audited_auth) == _FIVE,
    "today it opens those five and the three opened on 3 Dec": _guest_pages(auth_text) == _FIVE | {"screener", "validation", "bot"},
    "raw numbers: 997 names, 157.3 and 3.4 KB a name": (rn["names"], rn["mean_kb_a_name"]["series"], rn["mean_kb_a_name"]["metric"]) == (997, 157.3, 3.4),
    "the block is 97.9%: 153.1 MB of 156.5 MB; 6 names have none": (rn["history_block_share_pct"], rn["total_mb_by_part"]["series"], rn["total_mb"], rn["names_with_no_history_block"]) == (97.9, 153.1, 156.5, 6),
    "the evidence file counts 997 names too": fe["fundamentals_cache"]["rows"][0]["n_rows"] == 997,
    "the table is 51.9 MB, 14% of the database": (round(fund / 1024 ** 2, 1), round(100 * fund / db)) == (51.9, 14),
    "6 stored single-ticker results, the newest 25 Jul": (vic["n_rows"], vic["newest"][:10]) == (6, "2026-07-25"),
    "the report quotes them": all(q in report_text for q in quoted7),
}
for name, ok in facts7.items():
    N += 1
    if not ok:
        FAILS.append(("decision 7", name))
    print("decision 7 |", name, "|", "ok" if ok else "FAIL")

# ---- Decision 8 (golden cross's account; do the paper accounts get dividends?)
from datetime import date as _date

dv = json.loads((R / "dividend_credit_check.json").read_text(encoding="utf-8"))
acct = dv["accounts"]
spy_div = dv["spy"]["cash_dividends_alpaca_lists"]
report_text = Path("research/reports/00-audit.md").read_text(encoding="utf-8")
quoted8 = [
    "| Top 15 | 4 | $15.48 |", "| Strong Buy | 4 | $7.48 |", "| Top decile | 17 | $14.96 |",
    "| Creator | 0 | $0 |", "| The SPY account (golden cross) | 0 | $0 |",
    "25 payments, $37.92 in all", "ex-date 18 Sep,", "payable 30 Oct, $1.888834 a share",
    "13.125418 shares", "$24.79 was due", "0.25 points on $10,000", "34", "(-3.41%), and the bot audit shows the price-only figure beside it", "(-3.65%).", "would have $24.79 added back,",
]
paid = {n: (v["dividend_rows"], v["dividends_usd"]) for n, v in acct.items() if "dividend_rows" in v}
facts8 = {
    "paid: top 15 4 / $15.48, Strong Buy 4 / $7.48, top decile 17 / $14.96": (paid["composite_rebalance"], paid["score_threshold"], paid["top_decile_long"]) == ((4, 15.48), (4, 7.48), (17, 14.96)),
    "paid nothing: creator and the SPY account": (paid["creator_conviction"], paid["golden_cross"]) == ((0, 0), (0, 0)) and dv["accounts_paid_none"] == ["creator_conviction", "golden_cross"],
    "25 payments, $37.92 in all": (sum(v[0] for v in paid.values()), round(sum(v[1] for v in paid.values()), 2)) == (25, 37.92),
    "the harness row is the same account, counted once": acct["spy_harness"] == {"same_account_as": "golden_cross"},
    "one SPY dividend listed: ex 18 Sep, payable 30 Oct, $1.888834": len(spy_div) == 1 and (spy_div[0]["ex_date"], spy_div[0]["payable_date"], spy_div[0]["rate"]) == ("2026-09-18", "2026-10-30", 1.888834),
    "13.125418 shares, $24.79 due, none paid": (dv["spy"]["spy_shares_on_2_dec"], spy_div[0]["expected_usd_on_the_saved_position"], dv["spy"]["spy_dividend_rows_in_the_account"], dv["spy"]["spy_dividends_paid_usd"]) == (13.125418, 24.79, 0, 0),
    "$24.79 is 0.25 points on $10,000": round(100 * spy_div[0]["expected_usd_on_the_saved_position"] / 10_000, 2) == 0.25,
    "34 days from the payable date to the pull": (_date.fromisoformat(dv["pulled_at_utc"][:10]) - _date.fromisoformat(spy_div[0]["payable_date"])).days == 34,
    "the report quotes them": all(q in report_text for q in quoted8),
}
for name, ok in facts8.items():
    N += 1
    if not ok:
        FAILS.append(("decision 8", name))
    print("decision 8 |", name, "|", "ok" if ok else "FAIL")

# ---- Decision 11 (nothing per account is published)
from research.lab0 import publishable

audit_text = (R / "feature_usage_audit.md").read_text(encoding="utf-8")
evidence_text = (R / "feature_usage_evidence.json").read_text(encoding="utf-8")
report_now = Path("research/reports/00-audit.md").read_text(encoding="utf-8")
facts11 = {
    "the evidence file says 4 accounts, 1 active user": fe["users_by_role"]["rows"] == [{"accounts": 4, "active_users": 1}],
    "no per-account query has a row left": all(fe[name]["rows"] == [] for name in publishable.PER_ACCOUNT if name != "users_by_role"),
    "no row anywhere in the evidence file is about a role or a sign-in": not any(key in row for entry in fe.values() for row in entry.get("rows") or [] for key in ("role", "last_sign_in", "last_saved", "first_date", "last_write", "user_id")),
    "the audit and the report say 4 accounts, 1 active user": "4 accounts, 1 active user" in audit_text and "4 accounts, 1 active user" in report_now,
    "neither mentions a friend": "friend" not in audit_text.lower().replace("friends", "") and "1 friend" not in report_now,
}
for name, ok in facts11.items():
    N += 1
    if not ok:
        FAILS.append(("decision 11", name))
    print("decision 11 |", name, "|", "ok" if ok else "FAIL")

# ---- Gate item 1 (the job summary rebuilds from the stored run lists)
import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("gh_runs_for_check", "research/workstreams/ws-00/gh_runs.py")
_gh = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_gh)
_rebuilt = {name: _gh.summary_of(json.loads((R / f"gh_runs_{name}.json").read_text(encoding="utf-8"))) for name in _gh.JOBS}
_stored = json.loads((R / "gh_runs_summary.json").read_text(encoding="utf-8"))
gate = {
    "the job summary rebuilds exactly from the five stored run lists (45 figures)": _rebuilt == _stored and sum(len(c) for c in _rebuilt.values()) == 45,
    "the four files without scripts are marked in the report": Path("research/reports/00-audit.md").read_text(encoding="utf-8").count("not reproducible from the repo") >= 7,
    "892 runs across the five jobs": sum(c["runs"] for c in _rebuilt.values()) == 892,
}
for name, ok in gate.items():
    N += 1
    if not ok:
        FAILS.append(("gate", name))
    print("gate |", name, "|", "ok" if ok else "FAIL")

guard.assert_scratch()
print(f"\n{N} checks, {len(FAILS)} failed")
for f in FAILS:
    print("  FAILED:", f)
