"""What the company's own filings say happened to the shares under EXE in
February 2021. (the owner, 8 Dec 2026: "EXE: ... as a bankruptcy, not padding
across the same shares: Chesapeake's old shares were cancelled and new ones
issued in February 2021 ... In the lab, apply the CIVI rule: no return across
the gap, the later bars a separate stretch.") It GATHERS passages for the lead
to read and rules nothing. Written and committed before it is run.

WHY. His rule of 7 Dec 2026: every ruling on what an event is cites a filing
and a sentence. The sentence above is his; no filing has been read. The key
EXE (and CHK, the same bars: one SEC company number, 0000895126) has no
traded bar from 26 June 2020 to 10 February 2021 (days read on 8 Dec; no
close read to say this).

WHAT IS READ: the current reports (8-K) the company filed from 7 days before
to 7 days after 10 February 2021, nearest first, at most 4: the same rule and
the same functions as identity_filings.py, which this script only points at
another name. ONE MORE PATTERN is added to its three, because its patterns
were written for a ticker passing between companies and none looks for a
cancellation: sentences that speak of shares cancelled or extinguished, new
common stock, a plan of reorganisation or its effective date.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing list if it is not saved, then stop
    (nothing)      read the documents

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/identity_filings_exe.py --count-only
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import identity_filings as base  # noqa: E402  (starts on the scratch database and reads the one identity line)

OUT = base.HERE / "results" / "identity_filings_exe.json"


def main(argv: list[str]) -> int:
    base.PASSES, base.FIRST_CURRENT, base.NOTICES, base.PRICES = [("EXE", "0000895126", "2021-02-10")], [], (), []
    base.SAYS["cancelled"] = re.compile(r"cancel+ed|extinguish|new common stock|plan of reorgani[sz]ation|effective date|emerge[ds]? from",
                                        re.IGNORECASE)
    base.OUT = OUT          # base.main writes its result through results.write_new(OUT, ...): never over an earlier one
    return base.main(argv)


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
