"""The day Coca-Cola Enterprises' shares stopped trading, from its own filing.
One more read for the identity rule (the owner, 7 Dec 2026: "The names after they
left the index: cut as the rule says"). It GATHERS passages for the lead to
read and rules nothing. Written and committed before it is run.

WHY THIS ONE NAME. The key CCE is a member of the S&P 500 for five months,
January to May 2016, and its company number (0001491675, Coca-Cola
Enterprises, Inc.) is in none of SEC's dated lists, which begin in 2021. Its
price file runs on to 2026 with no gap, so the bars after the company ended
are another company's. The list's own date would cut them only from January
2021. The month entered on 2 May 2016 is held for 21 trading days, to about
1 June 2016, and the change log removes the name on 31 May 2016
(new_members.csv): a hold of the one-time 2016-2021 test would run across the
day unless the cut is made where the company's own filing puts it. Dates
only: no close has been read to say this.

WHAT IS READ: the current reports (8-K) the company filed from 7 days before
to 7 days after 31 May 2016, nearest first, at most 4: the same rule, the
same patterns and the same functions as identity_filings.py, which this
script only points at another name.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    (nothing)      read the documents

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/identity_filings_cce.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import identity_filings as base  # noqa: E402  (starts on the scratch database and reads the one identity line)

OUT = base.HERE / "results" / "identity_filings_cce.json"


def main(argv: list[str]) -> int:
    base.PASSES, base.FIRST_CURRENT, base.NOTICES, base.PRICES = [("CCE", "0001491675", "2016-05-31")], [], (), []
    base.OUT = OUT          # base.main writes its result through results.write_new(OUT, ...): never over an earlier one
    return base.main(argv)


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
