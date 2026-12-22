"""The audit's part 2, job B (13 Dec 2026): for each row of the committed
sample (audit/results/part2_sample.json), find the saved filings it cites and
look for its quoted words in them. It finds and matches; it judges no value.
A person reads each row against what is found. No return, no price, no call.

THE RULE, written before it is run.

- A row's filings are every SEC accession number (ten digits, two, six)
  anywhere in its values. A saved filing is any file under the data folder's
  raw/ whose name holds that number (raw/edgar_phase1/filings_read and
  raw/edgar_phase1/annual_reports are where the lab saves them).
- A row's quoted words are: the whole of each column whose name starts with
  "says" or "what_the_filing"; and every passage of 20 characters or more
  between single quotes in any other column (a quote opens after a space, a
  bracket or the start, and closes before a space, a stop, a comma, a colon,
  a bracket or the end). A passage is cut at each "..." or "…" into
  pieces; a piece under three words is not looked for.
- A saved filing is read as text by research.lab.annual_reports.as_text (a
  .gz file is opened first; index .json files are not read). Each piece is
  looked for in the text of the row's own saved filings, with all white space
  taken out of both: "exact". If it is not there, again with curly quotes
  made straight, dashes made "-", and the case ignored: "after quotes,
  dashes and case". If neither, it is looked for the same two ways in every
  saved S&P press release (raw/spglobal_press/releases) and in State Street's
  saved page, and where it is found is named. Otherwise "not found".
- For each piece found, 300 characters either side are kept for the reader.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part2_reread_find.py
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import annual_reports, engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "results" / "part2_sample.json"
OUT = HERE / "results" / "part2_reread_find.json"
ACCESSION = re.compile(r"(?<!\d)\d{10}-\d{2}-\d{6}(?!\d)")
QUOTED = re.compile(r"(?:(?<=[\s(\[])|^)'(.{20,}?)'(?=[\s.,;:)\]]|$)")
CUT = re.compile(r"\.\.\.|…")
WIDTH = 300


def loose(text: str) -> str:
    text = text.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub("[‐-―−]", "-", text)
    return text.lower()


def squeezed(text: str) -> tuple[str, list[int]]:
    """The text with all white space taken out, and where each kept character was."""
    kept, where = [], []
    for at, char in enumerate(text):
        if not char.isspace():
            kept.append(char)
            where.append(at)
    return "".join(kept), where


class Doc:
    def __init__(self, path: Path, root: Path):
        self.name = path.relative_to(root).as_posix()
        raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
        self.text = annual_reports.as_text(raw.decode("utf-8", errors="replace"))
        self.exact, self.where = squeezed(self.text)
        self.loose = loose(self.exact)

    def find(self, piece: str):
        target = "".join(piece.split())
        for how, hay, needle in (("exact", self.exact, target), ("after quotes, dashes and case", self.loose, loose(target))):
            at = hay.find(needle)
            if at >= 0:
                start, end = self.where[at], self.where[at + len(needle) - 1] + 1
                return {"how": how, "in": self.name, "context": self.text[max(0, start - WIDTH):end + WIDTH]}
        return None


def pieces_of(values: dict) -> list[dict]:
    out = []
    for column, value in values.items():
        value = value or ""
        if isinstance(value, list):
            value = " ".join(value)
        passages = [value] if column.startswith(("says", "what_the_filing")) else QUOTED.findall(value)
        for passage in passages:
            for piece in CUT.split(passage):
                piece = piece.strip(" '\"")
                if len(piece.split()) >= 3:
                    out.append({"column": column, "piece": piece})
    return out


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    root = paths.data_root()
    raw = paths.must_exist(paths.raw())
    index: dict[str, list[Path]] = {}
    for path in paths.must_exist(paths.raw("edgar_phase1")).rglob("*"):
        if path.is_file() and not path.name.endswith(".json"):
            for number in ACCESSION.findall(path.name):
                index.setdefault(number, []).append(path)
    others = sorted(paths.must_exist(paths.raw("spglobal_press", "releases")).glob("*.html")) + [raw / "statestreet" / "etf-dividend-distributions.html"]
    cache: dict[Path, Doc] = {}

    def doc(path: Path) -> Doc:
        if path not in cache:
            cache[path] = Doc(path, root)
        return cache[path]

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    rows_out, counts = [], {"rows": 0, "rows_citing_an_accession": 0, "accessions": 0, "accessions_saved": 0,
                            "pieces": 0, "exact": 0, "after quotes, dashes and case": 0, "elsewhere": 0, "not found": 0}
    for table in sample["by_table"]:
        for drawn in table["sample"]:
            values = {k if k is not None else "_extra": v for k, v in drawn["values"].items()}
            numbers = list(dict.fromkeys(ACCESSION.findall(" ".join(str(v) for v in values.values()))))
            saved = {number: [doc(p).name for p in index.get(number, [])] for number in numbers}
            own = [doc(p) for number in numbers for p in index.get(number, [])]
            found = []
            for piece in pieces_of(values):
                hit = next((h for h in (d.find(piece["piece"]) for d in own) if h), None)
                where = "own filing"
                if hit is None:
                    hit = next((h for h in (doc(p).find(piece["piece"]) for p in others) if h), None)
                    where = "elsewhere"
                result = dict(piece)
                if hit is None:
                    result["found"] = "not found"
                    counts["not found"] += 1
                else:
                    result.update({"found": hit["how"] if where == "own filing" else f"elsewhere ({hit['how']})", "in": hit["in"], "context": hit["context"]})
                    counts[hit["how"] if where == "own filing" else "elsewhere"] += 1
                counts["pieces"] += 1
                found.append(result)
            counts["rows"] += 1
            counts["rows_citing_an_accession"] += bool(numbers)
            counts["accessions"] += len(numbers)
            counts["accessions_saved"] += sum(bool(v) for v in saved.values())
            rows_out.append({"table": table["table"], "row": drawn["row"], "key": values.get("key") or values.get("ticker") or values.get("ex_date")
                             or values.get("period_end") or "", "accessions": saved, "pieces": found})
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, written before it was run",
           "what_this_is": "where each sampled row's cited filings are saved and whether its quoted words are in them; no value is judged",
           "counts": counts, "rows": rows_out}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"   {counts} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
