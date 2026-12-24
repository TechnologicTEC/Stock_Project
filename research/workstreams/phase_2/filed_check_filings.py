"""
CHECK 3 OF THE FILED FIGURES: A SAMPLE HELD TO THE FILINGS THEMSELVES. The method, the sample and the pass rule are this text and the
lists below, committed before the table is made and before any figure of the sample is looked at. NO RETURN IS READ, NO CALL IS
MADE: every filing is already on disk (raw/edgar_phase1/annual_reports, their first 2.5 MB, and filings_read, their data files).

THE SAMPLE. Companies chosen by name for the cases asked for, from those whose annual reports are on disk; the report of each by
SEED, and by SEED eight more reports of other companies:
  banks                              TCF Financial, the bank that merged with it (its SEC number is Chemical Financial's), First
                                     Niagara, Pinnacle Financial
  years that don't end in December   Cantel (July), CA (March), Macy's (January), Aspen Technology (June), Sally Beauty (September)
  changed its year end               Jefferies (its 2018 report covers eleven months, a 10-KT), Precision Castparts (2016, a 10-KT)
  a ticker that changed company      TCF (the old TCF Financial, then Chemical Financial under its name) and CZR (Caesars
                                     Entertainment, then Eldorado Resorts under its name): a report of each of the four companies
  a restated figure                  the first three companies, by SEC number, with annual reports of two years running on disk where
                                     SEC's facts give the earlier year's figure another value, over 1% apart, in the later report

A. THE FIGURES OF AN ANNUAL REPORT. For each report, the six ITEMS of its own year: the table's row for its year end (a balance, or a
   full year) under the first tag on the item's list, where that report is the filing that first gave it. The filing's text is searched
   for a line with the item's words (WORDS), and the numbers printed after them.
     printed first     the table's value, at the scale the report prints in, is the first number after such words: PASSES
     printed later     it is among the first four numbers after them: the line is printed out and read, for the column's year
     not found         no line with those words has it: the lines are printed out and read
   The scale (units, thousands or millions) is the one at which most of the report's figures are found.
B. TWELVE MONTHS PUT TOGETHER FROM THREE FILINGS. Visa (years to September) and Berkshire Hathaway, whose quarterly data files are on
   disk: every quarter end for which the three filings are there (the year, the year to date, the same part of the year before), net
   income and operating cash flow and revenue. The three pieces are read from the filings' own data files, for the whole company, and
   added up; the table's row for that day must be that number and be dated no earlier than the last of the three was filed.
C. A CHANGED YEAR END. For Jefferies and Precision Castparts every row of the table for net income from the year before the change
   to two years after is printed: no twelve months may be put together across the change, and nothing may come from the 10-KT, which is
   not a form the design reads.
D. A TICKER THAT CHANGED COMPANY. For the keys whose filings are TCF's or CZR's companies: whose filings each month has. The old TCF
   Financial (0000814184) up to July 2019 and Chemical Financial's number (0000019612) for the ticker after; the old Caesars
   (0000858339) up to July 2020 and Eldorado's (0001590895) after. And the assets handed over in the first month after are in the new
   company's own facts and not in the old one's.
E. A RESTATED FIGURE. The table keeps the first report's value, the first report prints it, and the later one prints the other.

THE PASS RULE. Every figure of A that is printed on the copy is the table's, in the column of its own year; every figure of B is equal; C, D
and E are as said. A figure whose statement lies beyond the 2.5 MB kept of the report is not judged and is listed. Whatever is read by
eye is recorded with its line. A figure the filing gives otherwise is a failure, brought to the owner, and no rule is changed for it.

RUN AGAIN on 24 Dec 2026, on the table made after the owner's rulings on report 02b, Section 5: the same sample, method and rule. Three
things are said here before that table was made. A bank's `Revenues` is before its interest cost: that is what the tag means and what
the skill says, by his ruling (point 3), so TCF Financial's is not a difference again. A twelve months of B that the table has blank
for two bases has no value to compare: it is listed with the two versions of its earlier part, and it is a failure if they are not
over 10% apart. And B's day is held as before: a day before the last of the copies on disk was filed is looked up in SEC's facts by eye.
The run of 23 Dec is results/filed_check_filings_run1.json. A third run, after his ruling on a figure below zero, has nothing new in its
rule: none of B's three items is on that list. The one before it is _run2. A fourth, after the decisions on the red team's review, has nothing new in it
either: no figure changed. The one before it is _run3.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_filings
"""
from __future__ import annotations

import gzip
import random
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_filings.json"
SEED = 23122026
NAMED = {
    "banks": ("0000814184", "0000019612", "0001051741", "0001115055"),
    "years that don't end in December": ("0000019446", "0000356028", "0000794367", "0000929940", "0001368458"),
    "changed its year end": ("0000096223", "0000079958"),
    "a ticker that changed company": ("0000814184", "0000019612", "0000858339", "0001590895"),
}
OTHERS, RESTATED = 8, 3
ITEMS = ("assets", "equity", "revenue", "net_income", "operating_cash_flow", "long_term_debt")
WORDS = {
    "assets": r"total assets",
    "equity": r"total (?:[a-z.,'’&\- ]{0,40})?(?:stockholders|shareholders|shareowners|common)[’'´`]?s?[’'´`]? ?(?:equity|investment)[a-z() ]{0,20}|total equity",
    "revenue": r"(?:total |net )?(?:operating )?(?:revenues?|net sales|sales)(?:, net)?",
    "net_income": r"net (?:income|earnings|loss|\(loss\) income|income \(loss\)|\(loss\) earnings|earnings \(loss\))[a-z,.'’()\- ]{0,70}",
    "operating_cash_flow": r"net cash (?:flows? )?(?:provided by|from|provided by \(used in\)|\(used in\) provided by|used in)[a-z(),\- ]{0,40}operating activities[a-z\- ]{0,30}|net cash from operations",
    "long_term_debt": r"long-term (?:debt|borrowings|obligations)[a-z,.'’()\- ]{0,70}",
}
NUMBER = re.compile(r"\(?\$? ?\(?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\)?")
SCALES = (1.0, 1e3, 1e6)
PIECES = {"0001403161": "Visa", "0001067983": "Berkshire Hathaway"}


def as_set(rows: list[dict]) -> set:
    """A table's rows, whatever their order, each blank equal to another (two NaNs are not)."""
    return {tuple("blank" if row[name] != row[name] else row[name] for name in filed.COLUMNS if name != "filings") for row in rows}


def the_blanked(cik: str, facts: dict, accepted: dict, table: list[dict]) -> list[dict]:
    """Every twelve months of B's three items that the table has blank for two bases, with each version of a part of the year before
    that was public by its day."""
    out = []
    for row in table:
        if row["item"] in ("revenue", "net_income", "operating_cash_flow") and row["kind"] == filed.BLANKED:
            given = filed._versions(filed._over_when_filed(filed._rows_of(facts, row["tag"], "USD"), accepted), accepted)
            parts = {f"{start} to {end}": [(day, value) for day, value, _ in found if day <= row["date"]] for (start, end), found in given.items()
                     if 355 <= (row["period_end"] - end).days <= 373 and 75 <= (end - start).days <= 290}
            out.append({"company": PIECES[cik], "item": row["item"], "tag": row["tag"], "period_end": row["period_end"], "dated": row["date"], "versions": parts,
                        "over_10_percent_apart": any(filed._far_apart(found[0][1], value) for found in parts.values() if found for _, value in found)})
    return out


def numbers_after(text: str, words: str, *, most: int = 4, within: int = 160) -> list[dict]:
    """[{"line", "numbers"}]: each place the words stand, with up to `most` numbers printed after them before the next word."""
    out = []
    for match in re.finditer(r"(?i)(?<![a-z])(?:" + words + r")", text):
        rest = text[match.end():match.end() + within]
        stop = re.search(r"[A-Za-z]{3,}", rest)
        found = [one.group(1).replace(",", "") for one in NUMBER.finditer(rest[:stop.start()] if stop else rest)]
        if found:
            out.append({"line": re.sub(r"\s+", " ", text[match.start():match.end() + (stop.start() if stop else within)]).strip()[:200], "numbers": found[:most]})
    return out


def is_printed(value: float, number: str, scale: float) -> bool:
    """Whether the number as printed is the value at the scale, rounded to the places printed. Signs are not compared: a loss is
    printed in brackets."""
    places = len(number.split(".")[1]) if "." in number else 0
    return abs(round(abs(value) / scale, places) - float(number)) < 0.5 * 10 ** -places * 1e-6 + 1e-9


def where_printed(value: float, lines: list[dict], scale: float) -> tuple[str, str | None]:
    """("printed first" | "printed later" | "not found", the line)."""
    best = ("not found", None)
    for line in lines:
        for k, number in enumerate(line["numbers"]):
            if is_printed(value, number, scale) and abs(value) >= scale:
                if k == 0:
                    return "printed first", line["line"]
                best = ("printed later", line["line"])
                break
    return best


def reports_on_disk() -> dict:
    """{company number: [(accession number, path)]} of the annual reports kept as text."""
    from research.lab import paths

    out = defaultdict(list)
    for path in sorted(paths.raw("edgar_phase1", "annual_reports").glob("CIK*.head.htm")):
        cik, accn = path.name[3:].split("_")[0], path.name.split("_")[1].split(".")[0]
        out[cik].append((accn, path))
    return out


def its_figures(cik: str, accn: str, facts: dict, table: list[dict]) -> tuple[str | None, list[dict]]:
    """(the report's year end, [the table's rows for the ITEMS of its own year that this report was the first to give])."""
    ends = Counter()
    for tag in ("Assets", "NetIncomeLoss", "StockholdersEquity"):
        for row in cover.rows_of(facts, "us-gaap", tag, "USD") + [one for one in ((facts["facts"]["us-gaap"].get(tag) or {}).get("units", {}).get("USD", [])) if one.get("form") == "10-KT"]:
            if row["accn"] == accn:
                ends[row["end"]] = max(ends[row["end"]], 1)
    if not ends:
        return None, []
    end = max(ends)
    out = []
    for item in ITEMS:
        kinds = {filed.YEAR} if filed.ITEMS[item].flow else {filed.BALANCE}
        for tag in filed.ITEMS[item].tags:
            row = next((one for one in table if one["item"] == item and one["tag"] == tag and one["period_end"].isoformat() == end and one["kind"] in kinds), None)
            if row is None:
                continue
            gave = [one for one in cover.rows_of(facts, "us-gaap", tag, "USD") if one["end"] == end and float(one["val"]) == row["value"] and one["accn"] == accn
                    and (not filed.ITEMS[item].flow or 350 <= (cover._day(end) - cover._day(one["start"])).days <= 380)]
            if gave and min(one["filed"] for one in gave) <= row["date"].isoformat():
                out.append({"item": item, "tag": tag, "value": row["value"], "dated": row["date"].isoformat()})
            break
    return end, out


def read_a_report(path: Path, figures: list[dict]) -> list[dict]:
    from research.lab.annual_reports import as_text

    text = as_text(path.read_text(encoding="utf-8", errors="replace"))
    lines = {one["item"]: numbers_after(text, WORDS[one["item"]]) for one in figures}
    scale = max(SCALES, key=lambda size: sum(where_printed(one["value"], lines[one["item"]], size)[0] != "not found" for one in figures))
    out = []
    for one in figures:
        where, line = where_printed(one["value"], lines[one["item"]], scale)
        out.append({**one, "scale": scale, "where": where, "line": line, "lines": [found["line"] for found in lines[one["item"]][:4]] if where == "not found" else []})
    return out


def the_restated(facts_of, tables, disk: dict) -> list[dict]:
    """Part E's three cases, by its rule."""
    out = []
    for cik in sorted(disk):
        if len(out) == RESTATED or len(disk[cik]) < 2 or facts_of(cik) is None:
            continue
        numbers = [accn for accn, _ in disk[cik]]
        found = None
        for item in ITEMS:
            for tag in filed.ITEMS[item].tags:
                by_period = defaultdict(dict)
                for row in cover.rows_of(facts_of(cik), "us-gaap", tag, "USD"):
                    if row["accn"] in numbers and (not filed.ITEMS[item].flow or 350 <= (cover._day(row["end"]) - cover._day(row["start"])).days <= 380):
                        by_period[row["end"]].setdefault(row["accn"], (row["filed"], float(row["val"])))
                for end, gave in sorted(by_period.items()):
                    ordered = sorted((day, value, accn) for accn, (day, value) in gave.items())
                    row = next((one for one in tables(cik) if one["item"] == item and one["tag"] == tag and one["period_end"].isoformat() == end and one["kind"] in (filed.YEAR, filed.BALANCE)), None)
                    if len(ordered) > 1 and row and row["date"].isoformat() == ordered[0][0] and abs(ordered[1][1] - ordered[0][1]) > 0.01 * max(abs(ordered[0][1]), abs(ordered[1][1])):
                        found = found or {"cik": cik, "item": item, "tag": tag, "period_end": end, "first": ordered[0], "later": ordered[1], "table": row["value"]}
        if found:
            out.append(found)
    return out


def the_pieces(cik: str) -> dict:
    """{(tag, start, end): (value, the day filed)} for the whole company, as first given by the company's data files on disk."""
    from research.lab import paths, xbrl_instance

    facts, out = cover._facts_file(cik), {}
    filed_on = {row["accn"]: row["filed"] for row in cover.rows_of(facts, "us-gaap", "Assets", "USD")}
    for path in sorted(paths.raw("edgar_phase1", "filings_read").glob(f"CIK{cik}_*.xml.gz")):
        accn = path.name.split("_")[1]
        if accn not in filed_on:
            continue
        body = gzip.decompress(path.read_bytes())
        for item in ("revenue", "net_income", "operating_cash_flow"):
            for tag in filed.ITEMS[item].tags:
                for one in xbrl_instance.facts(body, tag):
                    if one["members"] or one["start"] is None:
                        continue
                    key = (tag, one["start"], one["on"])
                    if key not in out or filed_on[accn] < out[key][1]:
                        out[key] = (one["value"], filed_on[accn])
    return out


def main() -> None:
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    disk, held, made = reports_on_disk(), {}, {}

    def facts_of(cik: str):
        if cik not in held:
            held[cik] = make.read_parts(((cik, None),))
        return held[cik][0]

    def tables(cik: str) -> list[dict]:
        if cik not in made:
            made[cik] = filed.figures_of(facts_of(cik), held[cik][1])
        return made[cik]

    draw = random.Random(SEED)
    chosen = []
    for group, companies in NAMED.items():
        for cik in companies:
            chosen.append((group, cik, *(disk[cik][-1] if group == "changed its year end" else draw.choice(disk[cik]))))
    rest = [cik for cik in sorted(disk) if cik not in {one for companies in NAMED.values() for one in companies} and facts_of(cik) is not None]
    chosen += [("others", cik, *draw.choice(disk[cik])) for cik in draw.sample(rest, OTHERS)]
    part_a = []
    for group, cik, accn, path in chosen:
        end, figures = its_figures(cik, accn, facts_of(cik), tables(cik))
        part_a.append({"group": group, "cik": cik, "accn": accn, "year_end": end, "figures": read_a_report(path, figures) if figures else []})

    # The table on disk must hold the very rows made here: the sample then speaks for it.
    whole = {index: run_settings.for_index(index) for index in make.INDEXES}
    frames = {index: settings.lab_tables("filed_figures", "filed_for") for index, settings in whole.items()}
    not_in_the_table = []
    for cik in sorted({one["cik"] for one in part_a} | set(PIECES)):
        for index in make.INDEXES:
            frame = frames[index]["filed_figures"]
            mine = frame[(frame["filings"] == cik).to_numpy()]
            if len(mine) and as_set(mine.drop(columns="filings").to_dict("records")) != as_set(filed.table_rows(facts_of(cik), held[cik][1])):
                not_in_the_table.append((index, cik))

    part_b = []
    for cik, company in PIECES.items():
        pieces = the_pieces(cik)
        for item in ("revenue", "net_income", "operating_cash_flow"):
            for row in tables(cik):
                if row["item"] != item or row["kind"] != filed.TWELVE:
                    continue
                part = [(start, end) for tag, start, end in pieces if tag == row["tag"] and end == row["period_end"] and 75 <= (end - start).days <= 290]
                for start, end in part:
                    year = next(((a, b) for tag, a, b in pieces if tag == row["tag"] and 350 <= (b - a).days <= 380 and 0 <= (start - b).days <= 6), None)
                    before = year and next(((a, b) for tag, a, b in pieces if tag == row["tag"] and a == year[0] and 355 <= (end - b).days <= 375), None)
                    if before:
                        three = [pieces[(row["tag"], *year)], pieces[(row["tag"], start, end)], pieces[(row["tag"], *before)]]
                        total = three[0][0] + three[1][0] - three[2][0]
                        part_b.append({"company": company, "item": item, "period_end": end.isoformat(), "table": row["value"], "filings": total, "last_filed": max(one[1] for one in three),
                                       "dated": row["date"].isoformat(), "equal": abs(total - row["value"]) < 0.5 and row["date"].isoformat() >= max(one[1] for one in three)})
                        break

    part_c = {}
    for cik, change in (("0000096223", date(2018, 11, 30)), ("0000079958", date(2016, 1, 3))):
        rows = [row for row in tables(cik) if row["item"] == "net_income" and row["tag"] == "NetIncomeLoss" and -400 <= (row["period_end"] - change).days <= 730]
        part_c[cik] = [{"period_end": row["period_end"].isoformat(), "kind": row["kind"], "value": None if row["kind"] == filed.BLANKED else row["value"], "dated": row["date"].isoformat()} for row in rows]

    part_d = []
    companies = set(NAMED["a ticker that changed company"])
    for index in make.INDEXES:
        frame = frames[index]["filed_for"]
        for key, rows in frame[[bool(companies & set(re.findall(r"\d{10}", of))) for of in frame["filings"]]].groupby("key"):
            runs = []
            for day, of in zip(rows["date"], rows["filings"]):
                if not runs or runs[-1][0] != of:
                    runs.append([of, day.isoformat(), day.isoformat()])
                runs[-1][2] = day.isoformat()
            part_d.append({"index": index, "key": key, "whose filings, first day, last day": runs})

    part_e = the_restated(lambda cik: facts_of(cik), tables, disk)
    for case in part_e:
        by_accn = dict(disk[case["cik"]])
        for which in ("first", "later"):
            day, value, accn = case[which]
            case[f"{which}_report"] = read_a_report(by_accn[accn], [{"item": case["item"], "tag": case["tag"], "value": value, "dated": day}])[0]

    where = Counter(one["where"] for report in part_a for one in report["figures"])
    result = {"what": "a sample of figures held to the filings themselves; the method, the sample and the pass rule are the script's own text", "the_method": __doc__, "no_return_read": True, "seed": SEED,
              "not_the_same_rows_as_the_table_on_disk": not_in_the_table, "a_annual_reports": part_a, "a_where": dict(where), "b_twelve_months": part_b,
              "b_equal": sum(one["equal"] for one in part_b), "b_values_equal": sum(abs(one["table"] - one["filings"]) < 0.5 for one in part_b),
              "b_blank_for_two_bases": [one for cik in PIECES for one in the_blanked(cik, *held[cik], tables(cik))], "c_changed_year_end": part_c, "d_ticker_that_changed_company": part_d, "e_restated": part_e}
    print(results.write_new(RESULT, result, default=str).name, len(part_a), "reports", dict(where), "| twelve months", result["b_equal"], "of", len(part_b), "equal,", result["b_values_equal"], "in value,", len(result["b_blank_for_two_bases"]), "blank | rows not the table's", not_in_the_table)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
