"""WS-18'S TWO ENTRIES MEASURED FROM VALUES ALONE, before registration (rulings F6, F10 and F17; design.md, Section 8, item 3). THE RULE IS THIS TEXT, committed before the
first run. NO RETURN IS READ, no IC is worked out and no call is made. Nothing here is a feature of the lab. (WS18-NSI is dropped: design.md, Section 12.)

THE VALUES, the design's own (Sections 2, 4 and 5), for every member in every discovery and validation month, January 2016 to May 2024
    WS18-RDM     research_and_development / market cap. No line filed is blank, never zero; a filed zero is zero; below zero is blank. SIC code 6798 has no value
    WS18-OCFP    operating_cash_flow / market cap. Below zero is kept. SIC codes 6000 to 6999 have no value
    Blank where the lab has no market cap. A name with no SIC code is kept. The figures are filed.figures' newest, at most 200 days old
    WS18-ALL     the average of the two's ranks, by the lab's own function: shown, and nothing follows from it here

EVERY ROW ALREADY SEEN, 28 of them
    the four controls                       the lab's control table
    the site's valuation factor's parts     its three ratios turned over, so that the cheaper is the higher, from the lab's own filed figures and market caps: net_income, equity and
                                            revenue over market cap, each only where it is above zero (the site leaves out a loss; a book value below zero has no ratio)
    WS-02's seven entries and WS02-ALL, and WS-06's thirteen     their own features, as they ran, on today's tables

LIKENESS. The rank correlation (Spearman) across the names of a month that have both, in months with at least 20 of them; the median over the months; each index by itself.
The size is read without its sign and held to the line before it is rounded.
    WS18-RDM    0.50 or more with any row, in either index: it goes to the owner, and nothing is registered (F10)
    WS18-OCFP   0.80 or more with any row, in either index: it is dropped and not replaced (F6). Under it with every one: it goes on
    a row with no month of 20 names with both is not measured, and that is no pass: the work stops and shows it
    Likeness between the two is shown and decides nothing.
TOO FEW VALUES, the one test of RULES.md: at least 20 names with a value in at least half of the window's months, in both indexes. An entry that fails is dropped.
ONE ENTRY LEFT: the work stops (F17). NOTHING MEASURED HERE CHANGES A DEFINITION.

SHOWN BESIDE IT, deciding nothing: coverage by index, year and sector (the universe table's, today's label); why a value is blank; and the share of WS18-RDM's values from each tag.

HOW IT IS MADE QUICK, AND HELD. The table of filed figures is cut to the items and periods a month can use, and company facts are not loaded, since the price features never read them.
In each index one whole month, the 61st, is made again from the whole tables and the lab's own source, and the run stops if one value of any row differs.

THE TABLES are the lab's own, held to their hashes, and the result names each hash, the control table's with them.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.values_only sp500|sp400     and then     follows
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

INDEXES, ENTRIES, ALL = ("sp500", "sp400"), ("WS18-RDM", "WS18-OCFP"), "WS18-ALL"
CONTROLS, PARTS = ("valuation", "growth", "profitability", "momentum"), ("EARNINGS_TO_PRICE", "BOOK_TO_PRICE", "SALES_TO_PRICE")
WS02 = ("WS02-GPA", "WS02-NOA", "WS02-INVCH", "WS02-PACC", "WS02-ACCR", "WS02-CFOA", "WS02-DGPA", "WS02-ALL")
PRICE = ("boll", "golden", "high52", "indmom", "lowivol", "lowvol", "macd", "resmom", "rev1m", "revind", "rsi", "season", "steady")
SEEN = (*CONTROLS, *PARTS, *WS02, *(f"WS06-{name.upper()}" for name in PRICE))
LINES = {"WS18-RDM": 0.50, "WS18-OCFP": 0.80}
MIN_NAMES, WORKERS, CHECKED, OLDEST = 20, 4, 60, 800
TABLES = ("filed_figures", "filed_for", "market_caps", "sic_codes", "spy_closes")
ITEMS = ("research_and_development", "operating_cash_flow", "net_income", "equity", "revenue", "assets", "minority_interest", "cash", "short_term_investments", "inventory",
         "current_assets", "current_liabilities", "long_term_debt", "long_term_debt_total", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "cost_of_revenue",
         "gross_profit", "interest_expense", "depreciation")
RESULTS = Path(__file__).resolve().parent / "results"


# --- the values -------------------------------------------------------------------------------------------

def entries(view) -> pd.DataFrame:
    """One row a name: the two entries, why each is blank, the tag research spending came from, and the three parts of the site's valuation factor."""
    from research.lab.features import filed

    codes = view.table("sic_codes")
    code = codes[(codes["date"] == view.as_of).to_numpy()].set_index("key")["sic"].reindex(view.keys()).astype(object)
    code = code.where(code.notna(), "").astype(str)
    cap = filed.market_caps(view)
    research, flow = filed.figures(view, "research_and_development"), filed.figures(view, "operating_cash_flow")
    out = pd.DataFrame(index=pd.Index(view.keys()))
    for name, got, left_out, words in ((ENTRIES[0], research, code == "6798", "a property trust"), (ENTRIES[1], flow, code.str.fullmatch(r"6\d{3}"), "a bank, an insurer or a property company")):
        why = pd.Series(None, index=out.index, dtype=object)
        below = got["value"] < 0 if name == ENTRIES[0] else pd.Series(False, index=out.index)
        for reason, where in ((words, left_out), ("no figure in date", got["value"].isna()), ("below zero", below), ("no market cap", cap.isna())):
            why = why.mask(why.isna() & where, reason)
        out[name], out[f"{name} blank"] = (got["value"] / cap).where(why.isna()), why
    out["RDM_tag"] = research["tag"].where(out[ENTRIES[0]].notna())
    for name, item in zip(PARTS, ("net_income", "equity", "revenue")):
        amount = filed.figures(view, item)["value"]
        out[name] = amount.where(amount > 0) / cap
    return out


def price_features() -> list:
    """WS-06's thirteen entries' own features, in the order of SEEN."""
    return [importlib.import_module(f"research.lab.features.ws_06.{name}").FEATURE for name in PRICE]


def one_month(view, controls: dict, sectors: dict) -> pd.DataFrame:
    """Every row of one month: the entries, their combination and all that is already seen."""
    from research.lab.features import combination
    from research.lab.features.ws_02 import combined

    out = entries(view)
    out[ALL] = combination.combined({name: out[name] for name in ENTRIES}, view.keys())
    found = {name: controls[name].values(view) for name in CONTROLS}
    found.update({one.label.id: one.values(view) for one in (*combined.FEATURE.members, *price_features())})
    found["WS02-ALL"] = combination.combined({one.label.id: found[one.label.id] for one in combined.FEATURE.members}, view.keys())
    for name in SEEN:
        if name not in PARTS:
            out[name] = pd.to_numeric(found[name], errors="coerce").reindex(out.index).astype(float)
    out["sector"] = [sectors.get((view.month.label, key), "none") for key in out.index]
    return out.rename_axis("key").reset_index().assign(month=view.month.label)


def trimmed(table: pd.DataFrame, first_day, last_day) -> pd.DataFrame:
    """The rows of the filed figures that a month from `first_day` to `last_day` can use."""
    ends, known = (np.array(table[name], dtype="datetime64[D]") for name in ("period_end", "date"))
    return table[(table["item"].isin(ITEMS) & (known <= np.datetime64(last_day, "D")) & (ends >= np.datetime64(first_day, "D") - np.timedelta64(OLDEST, "D"))).to_numpy()]


# --- what is written down of them -------------------------------------------------------------------------

def _pct(there: pd.Series) -> float:
    return round(100 * float(there.mean()), 1)


def covered(frame: pd.DataFrame, name: str, months: int) -> dict:
    there, names = frame[name].notna(), frame.groupby("month")[name].count()
    enough, some = int((names >= MIN_NAMES).sum()), names[names > 0]
    return {"of_all_members": _pct(there), "by_year": {year: _pct(part) for year, part in there.groupby(frame["month"].str[:4])},
            "by_sector": {str(sector): _pct(part) for sector, part in there.groupby(frame["sector"])}, "names_in_the_middle_month": int(names.median()),
            "first_month": some.index.min() if len(some) else None, "months_with_a_value": len(some), "months_with_20_names": enough, "enough": 2 * enough >= months}


def alike(frame: pd.DataFrame, names: list, others: list) -> dict:
    """{one: {other: the median over the months of the rank correlation across names}}, not rounded; None where no month has 20 names with both."""
    each = [rows[[*dict.fromkeys([*names, *others])]].astype(float).corr(method="spearman", min_periods=MIN_NAMES) for _, rows in frame.groupby("month", sort=True)]
    out: dict = {}
    for one in names:
        for other in others:
            there = [month.at[one, other] for month in each if np.isfinite(month.at[one, other])]
            out.setdefault(one, {})[other] = float(np.median(there)) if there else None
    return out


def follows(measured: dict) -> dict:
    """What follows, from {index: {"alike": {entry: {row: size}}, "coverage": {entry: {"enough": yes or no}}}}, by the rule above."""
    owner, dropped, gone = [], {}, []
    for entry in ENTRIES:
        few = [index for index in INDEXES if not measured[index]["coverage"][entry]["enough"]]
        if few:
            dropped[entry] = f"too few values ({', '.join(few)})"
        for index in INDEXES:
            for row in SEEN:
                size = measured[index]["alike"][entry][row]
                if size is None:
                    gone.append(f"{entry} and {row}, {index}")
                elif abs(size) >= LINES[entry]:
                    if entry == ENTRIES[1]:
                        dropped[entry] = "; ".join(filter(None, (dropped.get(entry), f"{row}, {index}: {size}")))
                    else:
                        owner.append(f"{entry} and {row}, {index}: {size}")
    left = [entry for entry in ENTRIES if entry not in dropped]
    owner = [said for said in owner if said.split(" and ")[0] not in dropped] + (["one entry is left (ruling F17)"] if len(left) < 2 else [])
    return {"go on to registration": [] if owner or gone else left, "to the owner": owner, "dropped": dropped, "not measured": gone}


# --- the run ----------------------------------------------------------------------------------------------

_KEPT: list = []


def _start() -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


def some_months(job: tuple) -> pd.DataFrame:
    """The rows of a run of months; `whole`: from the whole tables and the lab's own source."""
    from research.lab import run_settings

    index, labels, whole = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    tables, source, controls, parts = lab.lab_tables(*TABLES), lab.source(), lab.controls(), []
    if not whole:
        tables = {**tables, "filed_figures": trimmed(tables["filed_figures"], months[0].as_of, months[-1].as_of)}
        source.facts_of = lambda cik: None
    panel = lab.panel(months, source=source, tables=tables)
    for month in months:
        parts.append(one_month(panel.at(month.as_of), controls, lab.sectors))
        panel.forget(month.as_of)
    return pd.concat(parts, ignore_index=True)


def main(index: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import run_settings, working_copy
    from research.lab.features import filed
    from research.lab.results import write_new

    _start()
    commit = working_copy.require_clean()
    lab = run_settings.for_index(index)
    labels = [month.label for month in lab.months_in()]
    size = -(-len(labels) // WORKERS)
    with ProcessPoolExecutor(WORKERS + 1, initializer=_start) as pool:
        again = pool.submit(some_months, (index, [labels[CHECKED]], True))
        frame = pd.concat(list(pool.map(some_months, [(index, labels[at:at + size], False) for at in range(0, len(labels), size)])), ignore_index=True)
        pd.testing.assert_frame_equal(frame[frame["month"] == labels[CHECKED]].reset_index(drop=True), again.result(), check_exact=True)
    tables = {name: lab.lab_table(name).about["sha256"] for name in TABLES if name != "spy_closes"}
    got = {"what_it_is": "WS-18's two entries measured from values alone, by the rule in values_only.py; no return is read", "index": index, "commit": commit,
           "tables": {**tables, "spy_closes": lab.lab_table("spy_closes").about, "control_table": lab.controls().sha256}, "months": [labels[0], labels[-1], len(labels)], "member_months": len(frame),
           "month_made_twice_and_equal": labels[CHECKED], "coverage": {name: covered(frame, name, len(labels)) for name in (*ENTRIES, ALL)},
           "why_blank": {name: {str(why): int(n) for why, n in frame[f"{name} blank"].value_counts().items()} for name in ENTRIES},
           "research_spending_by_tag_pct": filed.share_by_tag([frame["RDM_tag"]]), "alike": alike(frame, list(ENTRIES), list(SEEN)), "alike_among_themselves": alike(frame, [*ENTRIES, ALL], [*ENTRIES, ALL])}
    print(index, len(frame), "member months; written to", write_new(RESULTS / f"values_only_{index}.json", got, default=str).name)


def show() -> None:
    from research.lab.results import write_new

    _start()
    measured = {index: json.loads((RESULTS / f"values_only_{index}.json").read_text(encoding="utf-8")) for index in INDEXES}
    got = follows(measured)
    nearest = {entry: {index: sorted(((row, round(size, 3)) for row, size in measured[index]["alike"][entry].items() if size is not None), key=lambda one: -abs(one[1]))[:5] for index in INDEXES} for entry in ENTRIES}
    write_new(RESULTS / "values_only_follows.json", {"what_it_is": "what follows from the two measures by the rule in values_only.py", "lines": LINES, **got, "nearest": nearest})
    print(got)
    print(nearest)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["follows"]:
        show()
    elif len(sys.argv) == 2 and sys.argv[1] in INDEXES:
        main(sys.argv[1])
    else:
        raise SystemExit(__doc__)
