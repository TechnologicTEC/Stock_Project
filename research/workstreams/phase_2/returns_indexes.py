"""
SEC'S LISTS OF FILINGS BY FORM, read for part A of the returns (26 Dec 2026; way C of Section 3 of returns_method.md, committed first). Every company that filed a
Form 10-12B from 2014 to today: its first and last, the exchange's certificate for it (forms that begin CERT), and its first reports after. No call is made and
nothing is decided: a new company is tied to its parent by returns_ways.py.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_indexes
"""
from __future__ import annotations

import gzip
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_indexes.json"
WORKERS = 4
FORM = "10-12B"
REPORTS = ("8-K", "10-Q", "10-K")


def row_of(line: str) -> dict | None:
    """One line of an index: the form, the company, its number, the day and the filing; None for a line that is not a filing's."""
    parts = line.rstrip().rsplit(None, 3)
    if len(parts) != 4 or not parts[3].startswith("edgar/") or not parts[1].isdigit():
        return None
    form, _, company = parts[0].partition("  ")
    return {"form": form.strip(), "company": company.strip(), "cik": parts[1].zfill(10), "filed": parts[2], "file": parts[3]}


def accession(file: str) -> str:
    return file.rsplit("/", 1)[-1].removesuffix(".txt")


def wanted(form: str) -> bool:
    return form in (FORM, FORM + "/A") or form.startswith("CERT") or form in REPORTS


def of_file(path: str) -> tuple[int, list[dict]]:
    """(the filings the index holds, those of the forms looked for)."""
    kept, seen = [], 0
    for line in gzip.decompress(Path(path).read_bytes()).decode("latin-1").splitlines():
        if "edgar/" not in line:
            continue
        seen += 1
        if wanted(line[:20].split("  ")[0].strip()):
            row = row_of(line)
            if row:
                kept.append(row)
    return seen, kept


def companies(rows: list[dict]) -> list[dict]:
    """One row for each company that filed a Form 10-12B, oldest first."""
    filers: dict[str, list[dict]] = {}
    for row in rows:
        if row["form"] in (FORM, FORM + "/A"):
            filers.setdefault(row["cik"], []).append(row)
    after: dict[str, list[dict]] = {}
    for row in rows:
        if row["cik"] in filers and row["form"] not in (FORM, FORM + "/A"):
            after.setdefault(row["cik"], []).append(row)
    out = []
    for cik, forms in filers.items():
        forms.sort(key=lambda row: row["filed"])
        first = forms[0]["filed"]
        certificates = sorted({row["filed"] for row in after.get(cik, []) if row["form"].startswith("CERT") and row["filed"] >= first})
        out.append({"cik": cik, "names": sorted({row["company"] for row in forms}), "first": first, "last": forms[-1]["filed"], "forms": len(forms), "accessions": sorted({accession(row["file"]) for row in forms}),
                    "certificates": certificates[:4], "first_reports": {form: min((row["filed"] for row in after.get(cik, []) if row["form"] == form and row["filed"] >= first), default=None) for form in REPORTS}})
    return sorted(out, key=lambda one: (one["first"], one["cik"]))


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    files = sorted(paths.raw("edgar_phase1", "form_indexes").glob("form_*.gz"))
    with ProcessPoolExecutor(WORKERS) as pool:
        got = list(pool.map(of_file, map(str, files)))
    rows = [row for _, kept in got for row in kept]
    found = companies(rows)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "indexes": len(files), "filings": sum(seen for seen, _ in got), "fewest_in_a_quarter": min(seen for seen, _ in got),
           "companies": len(found), "with_a_certificate": sum(bool(one["certificates"]) for one in found), "each": found}
    print(len(files), "indexes,", out["filings"], "filings, the fewest", out["fewest_in_a_quarter"], "|", len(found), "companies with a 10-12B,", out["with_a_certificate"], "with a certificate")
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
