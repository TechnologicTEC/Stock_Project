"""
THE REVIEW OF THE RETURNS FIXES, STEP 1 AND STEP 5: a saved filing's own sentences, shown to the reviewer. Nothing is decided here and nothing is written: it
takes the mark-up out of a filing on disk and prints the words around each place a pattern matches, so that a rate, an amount, a record day and a first day of
trading are read from the filing and not from the lab's table of what it says. No call is made and no price is read.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder>
    python -m research.reviews.returns.filing_words <accession> <pattern> [<pattern> ...] [--width N] [--most N] [--folder <a folder under filings_read>]
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

WIDTH, MOST = 220, 3


def plain_text(body: str) -> str:
    """The words of a filing with its mark-up out, entities read and white space made one space."""
    body = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", body)
    words = html.unescape(re.sub(r"(?s)<[^>]*>", " ", body)).replace("\xa0", " ")
    return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", words)).strip()


def snippets(text: str, pattern: str, *, width: int = WIDTH, most: int = MOST) -> list[str]:
    """The words around each match, `width` characters each side, the same words once, no more than `most`."""
    out: list[str] = []
    for found in re.finditer(pattern, text, flags=re.IGNORECASE):
        piece = text[max(0, found.start() - width):found.end() + width].strip()
        if piece not in out:
            out.append(piece)
        if len(out) == most:
            break
    return out


def text_of(accession: str, folder: Path) -> str:
    """The words of every file of one filing on disk, the whole filing first. None on disk is an error, never an empty reading."""
    files = sorted(Path(folder).glob(f"*_{accession}_*"), key=lambda path: (not path.name.endswith("whole.txt"), path.name))
    if not files:
        raise FileNotFoundError(f"no file of {accession} in {folder}")
    whole = [path for path in files if path.name.endswith("whole.txt")]
    return " ".join(plain_text(path.read_text(encoding="utf-8", errors="replace")) for path in (whole or files))


def main(argv: list[str]) -> None:
    from research.lab import paths

    words, width, most, folder = [], WIDTH, MOST, paths.raw("edgar_phase1", "filings_read")
    at = iter(argv)
    for word in at:
        if word == "--width":
            width = int(next(at))
        elif word == "--most":
            most = int(next(at))
        elif word == "--folder":
            folder = folder / next(at)
        else:
            words.append(word)
    if words[0] == "--jobs":                 # a file of lines "label ;; accession ;; pattern ;; pattern": what was searched for is kept beside what was read
        jobs = [[part.strip() for part in line.split(";;")] for line in Path(words[1]).read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]
        chosen = [job for job in jobs if len(words) < 3 or job[0].split()[0] in words[2:]]
    else:
        chosen = [["", words[0], *words[1:]]]
    for label, accession, *patterns in chosen:
        text = text_of(accession, folder)
        print(f"== {label} {accession}: {len(text):,} characters")
        for pattern in patterns:
            got = snippets(text, pattern, width=width, most=most)
            print(f"-- {pattern!r}: {len(got)}")
            for piece in got:
                print("   |", piece)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main(sys.argv[1:])
