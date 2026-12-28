"""
WHAT THE LAST THREE FILINGS SAY, held to the saved filings word for word, and what follows for each event by rulings CC and GG (the owner, 26 and 27 Dec 2026). As
returns_b_said.py does for part B, with its functions. Written and committed before any price is changed. No call, no price, no return.

  returns_cc_said.csv      each sentence: the event, what it gives, the filing. A sentence that speaks against the day is there too
  returns_cc_decided.csv   each event the last six calls were for: goes in or stays out, and why

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_cc_said
"""
from __future__ import annotations

from pathlib import Path

from research.workstreams.phase_2 import returns_b_said as part_b
from research.workstreams.phase_2.returns_events import plain, rows_of, tight

HERE = Path(__file__).resolve().parent
SAID, DECIDED = HERE / "returns_cc_said.csv", HERE / "returns_cc_decided.csv"
RESULT = HERE / "results" / "returns_cc_said.json"


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.workstreams.phase_2.returns_cc_calls import SEC_FOLDER

    folder, text = paths.raw("edgar_phase1", "filings_read"), {}

    def text_of(accession: str) -> str:
        if accession not in text:
            text[accession] = tight(" ".join(plain(path.read_bytes()) for where in (folder, folder / SEC_FOLDER) for path in sorted(where.glob(f"CIK*_{accession}_*"))))
        return text[accession]

    said, decided = rows_of(SAID), rows_of(DECIDED)
    wrong = part_b.not_there(said, text_of) + part_b.undecided(said, decided)
    if wrong:
        raise SystemExit("\n".join(wrong))
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "sentences_held": len(said), "filings": len(text), "decided": {f"{row['key']} {row['day']}": [row["goes_in"], row["why"]] for row in decided}}
    print(results.write_new(RESULT, out).name, len(said), "sentences,", len(text), "filings;", {name: one[0] for name, one in out["decided"].items()})


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
