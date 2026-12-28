"""
WHAT EACH FILING OF PART B SAYS, held to the saved filing word for word, and what follows for the event by ruling R: "An event goes in only if a filing gives its
terms and its day. Any other stays out and is named." Written and committed before any price is changed. No call, no price, no return.

  returns_b_said.csv      each sentence: the event, what it gives, the filing
  returns_b_decided.csv   each event asked about: goes in or stays out, and why. The first day without it is
                            the day named, where it began at 12:01 a.m. that day or the new shares began to trade "regular way" that day
                            the next trading day, where it was completed on a day at no hour, or after the close
                            by the exchange's own rule from the record day, for a dividend: two trading days before it until 4 Sep 2017, one from then on

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_b_said
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from research.workstreams.phase_2.returns_events import plain, rows_of, tight

HERE = Path(__file__).resolve().parent
SAID, DECIDED = HERE / "returns_b_said.csv", HERE / "returns_b_decided.csv"
RESULT = HERE / "results" / "returns_b_said.json"


def not_there(rows: list[dict], text_of) -> list[str]:
    """The rows whose sentence is not in its filing. text_of(accession) gives the filing's words without spaces."""
    return [f"{row['key']} {row['day']} {row['fact']} {row['accession']}" for row in rows if not row["says"].strip() or tight(row["says"]) not in text_of(row["accession"])]


def undecided(said: list[dict], decided: list[dict]) -> list[str]:
    """What does not hold between the two tables: an event with sentences and no decision, one decided twice, and one that goes in with no terms or no day said."""
    out, named = [], Counter((row["key"], row["day"]) for row in decided)
    facts: dict = {}
    for row in said:
        facts.setdefault((row["key"], row["day"]), []).append(row["fact"])
    out += [f"{key} {day}: decided {count} times" for (key, day), count in named.items() if count > 1]
    out += [f"{key} {day}: sentences and no decision" for key, day in facts if (key, day) not in named]
    for row in decided:
        said_of = " ".join(facts.get((row["key"], row["day"]), []))
        if row["goes_in"] == "yes" and not (any(word in said_of for word in ("terms", "amount")) and "day" in said_of or row["day_from"]):
            out.append(f"{row['key']} {row['day']}: goes in with no terms or no day")
        if row["goes_in"] not in ("yes", "no") or not row["why"].strip():
            out.append(f"{row['key']} {row['day']}: neither yes nor no, or no reason")
    return out


def main() -> None:
    from research.lab import engine_pin, paths, results

    folder, text = paths.raw("edgar_phase1", "filings_read"), {}

    def text_of(accession: str) -> str:
        if accession not in text:
            text[accession] = tight(" ".join(plain(path.read_bytes()) for path in sorted(folder.glob(f"CIK*_{accession}_*"))))
        return text[accession]

    said, decided = rows_of(SAID), rows_of(DECIDED)
    wrong = not_there(said, text_of) + undecided(said, decided)
    if wrong:
        raise SystemExit("\n".join(wrong))
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "sentences_held": len(said), "filings": len(text), "decided": len(decided),
           "goes_in": [f"{row['key']} {row['day']}" for row in decided if row["goes_in"] == "yes"],
           "stays_out": {f"{row['key']} {row['day']}": row["why"] for row in decided if row["goes_in"] == "no"}}
    print(results.write_new(RESULT, out).name, len(said), "sentences,", len(text), "filings; in", len(out["goes_in"]), "out", list(out["stays_out"]))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
