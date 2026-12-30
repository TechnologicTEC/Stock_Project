"""
WS-18's three registry entries held to the design's drafts, to the result files and to the rulings.

WHAT IS HELD, each by its own reading here and not by the workstream's
  the words        research/registry/ws_18.yaml beside the yaml of the design's Section 6, word for word (line breaks and
                   spacing aside), but for the places the draft marks <...>. What fills each place is written out
  the figures      every likeness and every coverage written into a marked place, beside results/values_only_<index>.json:
                   the entry's figure must be the file's, rounded to the decimals the entry gives; every row of the file
                   must be in the entry; and the lines of rulings F10 and F6 are read from the file's own figures
  ruling F18       its words in the workstream's LOG.md, in quotes in WS18-RDM's entry, word for word
  the rest         the tier, sign and seed of each entry beside the draft's; the seeds in WS-18's range and held by no
                   other entry; what the lab's own check says (research.lab.registry: no problem named, each entry
                   accepted as registered and unchanged since its first commit); and the program's count of tests

NOTHING HERE COMPUTES OR READS A RETURN. The figures of the site's valuation factor that the entries quote are looked
for, as written, in the files the entries name for them.

    (from the working copy's top) python -m research.reviews.ws_18.registry_held
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
WORKSTREAM = REPO / "research" / "workstreams" / "ws_18"
PLACE = re.compile(r"<[^<>]+>", re.S)
NAMES = {"valuation": "the site's valuation factor", "EARNINGS_TO_PRICE": "earnings to price", "BOOK_TO_PRICE": "book to price", "SALES_TO_PRICE": "sales to price"}
PAIR = r"\s+(-?\d+\.\d+)\s+and\s+(-?\d+\.\d+)"
INDEXES = (("sp500", "S&P 500"), ("sp400", "S&P 400"))
EXPECTED = {"WS18-RDM": ("A", 1, 18000002), "WS18-OCFP": ("A", 1, 18000003), "WS18-ALL": ("B", 1, 18000004)}       # as the design's drafts have them
ROWS_ALREADY_SEEN = 28                                    # the four controls, the valuation factor's three parts, WS-02's eight and WS-06's thirteen


def draft_of(design: str) -> str:
    """The yaml of the design's Section 6."""
    section = design[design.index("\n## 6."):]
    start = section.index("```yaml") + len("```yaml")
    return section[start:section.index("```", start)].strip()


def _loose(text: str) -> str:
    return r"\s+".join(re.escape(word) for word in text.split())


def held_to_the_draft(registry: str, draft: str) -> tuple[list | None, str | None]:
    """([(the marked place, what fills it)], None) where the registry is the draft word for word but for the marked places;
    (None, what differs) otherwise."""
    places = [" ".join(place.split()) for place in PLACE.findall(draft)]
    pattern = r"\s*(.+?)\s*".join(_loose(chunk) for chunk in PLACE.split(draft))
    found = re.fullmatch(r"\s*" + pattern + r"\s*", registry, re.S)
    if found:
        return [(place, " ".join(filled.split())) for place, filled in zip(places, found.groups())], None
    mark = "\x00"
    ours, theirs = PLACE.sub(mark, draft).split(), registry.split()
    apart = [f"the draft has {' '.join(ours[a:b]) or 'nothing'!r} where the entry has {' '.join(theirs[c:d]) or 'nothing'!r}"
             for kind, a, b, c, d in difflib.SequenceMatcher(None, ours, theirs, autojunk=False).get_opcodes()
             if kind != "equal" and not any(mark in word for word in ours[a:b])]
    return None, "; ".join(apart[:5]) or "the words differ, and the place was not found"


def _is(written: str, value: float) -> bool:
    decimals = len(written.split(".")[1])
    return abs(float(written) - round(float(value), decimals)) < 10 ** -(decimals + 3)


def likeness_problems(text: str, one: dict, other: dict) -> tuple[int, list]:
    """(figures held, problems): every row of the result files in the entry's words, the first index then the second."""
    count, problems = 0, []
    for key in one:
        name = NAMES.get(key, key)
        found = re.search(re.escape(name) + PAIR, text)
        if not found:
            problems.append(f"{key}: in the result file and not in the entry")
            continue
        for written, value in zip(found.groups(), (one[key], other[key])):
            count += 1
            if not _is(written, value):
                problems.append(f"{key} ({name}): the entry says {written} and the result file {value}")
    return count, problems


def coverage_problems(text: str, one: dict, other: dict) -> tuple[int, list]:
    """(figures held, problems): the share of all member months and each year's, for the first index then the second."""
    count, problems = 0, []
    for (_, label), result in zip(INDEXES, (one, other)):
        found = re.search(re.escape(label) + r"\s+(\d+\.\d+)%:\s*((?:\d{4}\s+\d+\.\d+[,.]?\s*)+)", text)
        if not found:
            problems.append(f"{label}: no coverage in the entry")
            continue
        count += 1
        if not _is(found.group(1), result["of_all_members"]):
            problems.append(f"{label}: the entry says {found.group(1)} and the result file {result['of_all_members']}")
        years = dict(re.findall(r"(\d{4})\s+(\d+\.\d+)", found.group(2)))
        for year, value in result["by_year"].items():
            if year not in years:
                problems.append(f"{label} {year}: in the result file and not in the entry")
                continue
            count += 1
            if not _is(years[year], value):
                problems.append(f"{label} {year}: the entry says {years[year]} and the result file {value}")
        problems += [f"{label} {year}: in the entry and not in the result file" for year in years if year not in result["by_year"]]
    return count, problems


def ruling_in(log: str, name: str) -> str:
    """A ruling's words as the workstream's log has them."""
    return re.search(rf"^- {re.escape(name)}\. (.+)$", log, re.M).group(1).strip()


def quotes(ruling: str, text: str) -> bool:
    """Whether the text holds the ruling in quotes, word for word."""
    return '"' + " ".join(ruling.split()) + '"' in " ".join(text.split())


def _sizes(alike: dict, line: float) -> dict:
    return {"largest": max(abs(value) for value in alike.values()), "at_the_line_or_over": sorted(key for key, value in alike.items() if abs(value) >= line)}


def main() -> None:
    import yaml

    from research.lab import paths, registry, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    path = REPO / "research" / "registry" / "ws_18.yaml"
    text, design, log = (one.read_text(encoding="utf-8") for one in (path, WORKSTREAM / "design.md", WORKSTREAM / "LOG.md"))
    filled, apart = held_to_the_draft(text, draft_of(design))
    measured = {index: json.loads((WORKSTREAM / "results" / f"values_only_{index}.json").read_text(encoding="utf-8")) for index, _ in INDEXES}
    got = {"what": "WS-18's registry entries beside the design's drafts, the result files and the rulings; no return is read",
           "the_words": {"the_same_but_for_the_marked_places": filled is not None, "what_differs": apart,
                         "marked_places": [{"place": place, "words_filled_in": len(words.split()), "begins": words[:90]} for place, words in filled or []]}}
    if filled is not None:
        by_entry = {"WS18-RDM": (filled[2][1], filled[3][1], 0.50), "WS18-OCFP": (filled[4][1], filled[5][1], 0.80)}
        got["the_figures"] = {}
        for entry, (likeness, coverage, line) in by_entry.items():
            alike = [measured[index]["alike"][entry] for index, _ in INDEXES]
            held_likeness, wrong_likeness = likeness_problems(likeness, *alike)
            held_coverage, wrong_coverage = coverage_problems(coverage, *(measured[index]["coverage"][entry] for index, _ in INDEXES))
            got["the_figures"][entry] = {"rows_in_the_result_file": [len(one) for one in alike], "rows_expected": ROWS_ALREADY_SEEN,
                                         "likenesses_held": held_likeness, "coverages_held": held_coverage, "problems": wrong_likeness + wrong_coverage,
                                         "the_line": line, "sizes_by_index": {index: _sizes(one, line) for (index, _), one in zip(INDEXES, alike)}}
        others = [abs(value) for index, _ in INDEXES for key, value in measured[index]["alike"]["WS18-RDM"].items() if key != "valuation"]
        ruling = ruling_in(log, "F18")
        got["ruling_F18"] = {"in_the_entry_word_for_word": quotes(ruling, filled[2][1]), "words": len(ruling.split()),
                             "every_other_row_is_under_0_28": max(others) < 0.28, "the_largest_other_row": max(others)}
        got["the_valuation_factors_own_rows"] = {
            "2016_to_2021_in_ws-00.yaml": all(part in (REPO / "research" / "registry" / "ws-00.yaml").read_text(encoding="utf-8") for part in ("+0.0113, t 0.55", "+0.0068, t 0.37")),
            "2021_to_2026_in_report_00": all(part in (REPO / "research" / "reports" / "00-audit.md").read_text(encoding="utf-8") for part in ("+0.0218 (1.17)", "+0.0249 (1.48)")),
            "written_the_same_in_both_entries": all(" ".join(text.split()).count(part) == 2 for part in ("+0.0113 (t 0.55) and +0.0068 (t 0.37)", "+0.0218 (t 1.17) and +0.0249 (t"))}
    entries = {str(entry["id"]): entry for entry in yaml.safe_load(text)["questions"]}
    first, last = registry.seed_range(path.name)
    every = "\n".join(one.read_text(encoding="utf-8") for one in sorted(registry.FOLDER.glob("*.yaml")))
    got["the_rest"] = {}
    for entry_id, expected in EXPECTED.items():
        entry = entries[entry_id]
        try:
            registry.registered(entry_id)
            refused = None
        except Exception as error:                                                   # whatever the lab's check refuses it for is written down
            refused = f"{type(error).__name__}: {error}"
        seed = entry["noise_seed"]
        got["the_rest"][entry_id] = {"tier_sign_seed": [entry["tier"], entry["predicted_sign"], seed], "as_the_draft": (entry["tier"], entry["predicted_sign"], seed) == expected,
                                     "seed_in_the_range": first <= seed <= last, "times_the_seed_is_written_in_the_registry": len(re.findall(rf"(?<!\d){seed}(?!\d)", every)),
                                     "status": entry["status"], "result": entry["result"], "n_variants_tried": entry["n_variants_tried"],
                                     "refused_by_the_labs_check": refused}
    got["combines"] = entries["WS18-ALL"]["combines"]
    got["entries_in_the_file"] = sorted(entries)
    got["the_labs_check_names"] = registry.check_file(path)
    count = registry.test_count(sorted(registry.FOLDER.glob("*.yaml")))
    got["the_count_of_tests"] = {"total": count["total"], "by_file": {name: n for name, n in count["by_file"].items() if n}}
    written = results.write_new(Path(__file__).resolve().parent / "results" / "registry_held.json", got)
    print("the same but for the marked places:", got["the_words"]["the_same_but_for_the_marked_places"], "|", len(filled or []), "places | written to", written.name)
    for entry, one in got.get("the_figures", {}).items():
        print(f"  {entry}: likenesses held {one['likenesses_held']}, coverages held {one['coverages_held']}, problems {len(one['problems'])}, sizes {one['sizes_by_index']}")
    print("  F18:", got.get("ruling_F18"), "\n  valuation rows:", got.get("the_valuation_factors_own_rows"))
    print("  the rest:", {name: (one["tier_sign_seed"], one["as_the_draft"], one["refused_by_the_labs_check"]) for name, one in got["the_rest"].items()})
    print("  the lab's check names:", got["the_labs_check_names"], "| the count of tests:", got["the_count_of_tests"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
