"""
Two repairs to the engine's reconstructed fundamentals (registry WS00-S2, S3).

Neither changes engine code. Each produces an input the unmodified engine then
scores: a filing history with the missing fourth quarters put in, or an EPS
growth figure to hand to `rebuild.score_dates(adjust=...)`.

S3, the skipped quarter. The engine keeps a flow metric's quarterly facts and
drops its annual ones whenever any quarterly fact exists
(edgar_fundamentals.py:142). Most companies file no separate fourth-quarter
figure: the 10-K gives the year. So the engine's "trailing twelve months", the
last four quarterly facts it can see, is three quarters of one year plus an
older quarter standing in for the missing fourth. `add_fourth_quarters` derives
the fourth quarter as the year minus the other three.

S2, EPS across a split. EPS growth compares trailing EPS now with trailing EPS a
year earlier, each as first filed. A fact filed before a split is on the old
share basis. `eps_growth_on_one_basis` divides each EPS fact by the splits that
took effect after it was filed, then applies the engine's own formula.
"""
from __future__ import annotations

from datetime import date, timedelta

from research.lab0 import splits

# The three earlier quarters of a fiscal year end about 273, 182 and 91 days
# before the year end; a 52/53-week calendar moves each by a few days.
_IN_YEAR = (timedelta(days=60), timedelta(days=290))
_AT_YEAR_END = timedelta(days=10)


def annual_flow_series(companyfacts: dict) -> dict[str, list[dict]]:
    """{metric: annual facts} for the flow metrics, read exactly as the engine
    reads quarterly ones (same tags, same forms, the value as first filed, one
    row per period end), in the filer's reporting currency."""
    from engine.data_sources import edgar_fundamentals as engine

    facts_root = companyfacts.get("facts") or {}
    concepts = {**(facts_root.get("ifrs-full") or {}), **(facts_root.get("us-gaap") or {})}
    out: dict[str, list[dict]] = {}
    for metric, (tags, kind, is_flow) in engine.METRIC_SPEC.items():
        if not is_flow:
            continue
        annual: dict[str, dict] = {}
        for tag in tags:
            node = concepts.get(tag)
            if not node:
                continue
            unit_key, currency = engine._unit_and_currency(node.get("units") or {}, kind)
            if unit_key is None:
                continue
            for fact in node["units"][unit_key]:
                end, filed, value = fact.get("end"), fact.get("filed"), fact.get("val")
                if not engine._accepted_form(fact.get("form")) or end is None or filed is None or value is None:
                    continue
                if engine._period_kind(fact.get("start"), end) != "annual":
                    continue
                current = annual.get(end)
                if current is None or filed < current["filed"]:
                    annual[end] = {"end": end, "filed": filed, "value": float(value), "currency": currency}
        out[metric] = sorted(annual.values(), key=lambda row: row["end"])
    return out


def add_fourth_quarters(quarterly: list[dict], annual: list[dict]) -> tuple[list[dict], dict]:
    """(`quarterly` with derived fourth quarters added, report).

    For each annual fact: if exactly three quarterly facts end inside its year
    and none ends at its end, a fact is added at the year end with the value
    annual minus the three, public from the day the last of those four inputs
    was filed. A year that already has a quarter at its end is left alone
    ("already_complete"); any other is left alone and counted ("not_fitting")."""
    report = {"added": 0, "already_complete": 0, "not_fitting": 0}
    added = []
    ends = [(date.fromisoformat(f["end"]), f) for f in quarterly]
    for year in annual:
        year_end = date.fromisoformat(year["end"])
        if any(abs(end - year_end) <= _AT_YEAR_END for end, _ in ends):
            report["already_complete"] += 1
            continue
        inside = [f for end, f in ends if _IN_YEAR[0] < year_end - end < _IN_YEAR[1]]
        if len(inside) != 3:
            report["not_fitting"] += 1
            continue
        added.append({"end": year["end"], "filed": max([year["filed"], *(f["filed"] for f in inside)]),
                      "value": year["value"] - sum(f["value"] for f in inside), "currency": year["currency"]})
        report["added"] += 1
    if not added:
        return quarterly, report
    return sorted([*quarterly, *added], key=lambda row: row["end"]), report


def eps_growth_on_one_basis(eps_series: list[dict], events: list[tuple[date, float]], as_of: date) -> float | None:
    """The engine's EPS growth (trailing twelve months against the twelve before)
    with every EPS fact first put on the share basis of `as_of`: divided by the
    factor of any split after its filing and on or before `as_of`. None where
    the engine would have none."""
    from engine import screener_history

    rebased = [{**fact, "value": fact["value"] / splits.factor_between(events, date.fromisoformat(fact["filed"]), as_of)}
               for fact in eps_series or []]
    return screener_history._pct_growth(screener_history._ttm_sum(rebased, as_of),
                                        screener_history._ttm_sum(rebased, as_of, quarters_back=4))
