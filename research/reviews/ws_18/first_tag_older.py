"""
How often the registered definition takes a figure from the first tag that is OLDER than one the second tag has.

WHY. The days check named one figure dated 111 days after its part was filed. Followed in the facts file, it is a case of
the definition's own rule: "under the first of the lab's two tags that has one", which the design gives as "only where
that has no figure in date, the same [under the second tag], even if it is newer". This counts the member months in which
that rule decides the value: the first tag has a figure in date, and the second has one, with a value, for a LATER
period, public by the scoring day. It is a size for a known limit of the definition, and changes nothing. The rule was
written here after that one case was seen and before anything was counted.

NOTHING HERE COMPUTES OR READS A RETURN, and nothing makes a call.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_18.first_tag_older sp500
"""
from __future__ import annotations

import json

from research.reviews.ws_18 import own_values as own

ENTRY_OF = {"research_and_development": own.RDM, "operating_cash_flow": own.OCFP}
KEPT = 40


def older_than_the_second(rows, tags, day):
    """(the first tag's figure, the second tag's) where the first has a figure in date, with a value or blanked, and the second
    has a value for a later period, public by the day; None otherwise."""
    first = own.figure_on(rows, tags, day)
    if first.state == "none" or first.tag != tags[0]:
        return None
    second = own.figure_on(rows, tags[1:], day)
    if second.state != "value" or second.period_end <= first.period_end:
        return None
    return first, second


def main(index: str) -> None:
    from research.lab import paths, results, run_settings, working_copy
    from research.lab0 import guard
    from research.reviews.ws_18 import compare_values

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    values = compare_values.own_values_held(own.values_file(index), json.loads((own.RESULTS / f"own_values_{index}.json").read_text(encoding="utf-8")))
    has = {entry: {(month, key) for month, key, value in zip(values["month"], values["key"], values[entry]) if value == value} for entry in ENTRY_OF.values()}
    settings = run_settings.for_index(index)
    tables = settings.lab_tables("filed_figures", "filed_for")
    figures = tables["filed_figures"]
    figures = figures[figures["item"].isin(list(own.TAGS)) & figures["kind"].isin(list(own.FIGURE_KINDS))]
    rows_of: dict[tuple, list] = {}
    for public, filings, item, tag, end, kind, value in zip(figures["date"], figures["filings"], figures["item"], figures["tag"], figures["period_end"], figures["kind"], figures["value"]):
        rows_of.setdefault((str(filings), str(item)), []).append((public, str(tag), end, str(kind), value))
    filings_of = {(day, str(key)): str(filings) for day, key, filings in zip(tables["filed_for"]["date"], tables["filed_for"]["key"], tables["filed_for"]["filings"])}
    got = {"what": "member months where the first tag's figure is taken and the second tag has a value for a later period; no return is read", "index": index, "commit": commit, "each": {}}
    for item, entry in ENTRY_OF.items():
        with_a_value, blanked, named, sizes = 0, 0, [], []
        for month in settings.months_in():
            for key in settings.members[month.label]:
                found = older_than_the_second(rows_of.get((filings_of.get((month.as_of, key)), item), ()), own.TAGS[item], month.as_of)
                if found is None:
                    continue
                first, second = found
                if first.state == "blanked":
                    blanked += 1
                elif (month.label, key) in has[entry]:
                    with_a_value += 1
                    sizes.append(abs(first.value - second.value) / max(abs(first.value), abs(second.value), 1.0))
                    named.append({"month": month.label, "key": key, "taken": first.value, "its_period_end": str(first.period_end), "the_second_tags": second.value,
                                  "its_period_end_": str(second.period_end)})
        sizes.sort()
        got["each"][entry] = {"values_on_a_figure_older_than_the_second_tags": with_a_value, "of_values": len(has[entry]),
                              "companies": len({one["key"] for one in named}), "blank_by_the_labs_rule_where_the_second_tag_has_a_newer_figure": blanked,
                              "the_two_figures_apart_middle_and_most": [round(sizes[len(sizes) // 2], 4), round(sizes[-1], 4)] if sizes else None,
                              "apart_by_over_10_percent": sum(size > 0.10 for size in sizes), "the_first": named[:KEPT]}
        print(index, entry, {name: one for name, one in got["each"][entry].items() if name != "the_first"})
    results.write_new(own.RESULTS / f"first_tag_older_{index}.json", got)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
