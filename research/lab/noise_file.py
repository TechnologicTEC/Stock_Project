"""
A run's noise features' t values, saved beside its report so that a noise bar can be computed again without the prices (the owner,
24 Dec 2026, on issue 12 of the review of WS-06: "the noise features' t values are not saved").

THE FILE is research/workstreams/ws_XX/results/<ENTRY-ID>_<index>_noise<N>.json for the entry's run N in that index, written by the
harness just before the report, which names it with a digest of its values.

THE FORM, the smallest that does it (measured 24 Dec 2026 on 40,000 drawn t's, a run's number of them): each row's t values in the
order drawn, as whole ten-thousandths in one line of text, "-" for a feature with no t. About 230 KB a run, and 100 KB inside git.
Text at four decimals is 300 and 110 KB; numbers of four bytes 160 and 148 KB, which nobody can read and the check before a push cannot
see into. A bar comes back to four decimals; the report prints two.

THE ROWS are those of the report's tables of both bars, and nothing is saved twice:
  "21, every month"              all 20,000: Tier B's bar at 0.5% and the FDR step's share read them all, the 5% bar the first 4,000
  "21, by split: discovery"      4,000, and the same for validation and for "21, incremental"
  "63, the fixed offset"         4,000, and the same for 126
"""
from __future__ import annotations

import hashlib

from research.lab import placebo

TEN_THOUSANDTHS = 10_000
WHAT = ("the t values of this run's sticky noise features, one line a row of the report, in the order drawn, in ten-thousandths ('-': no t). "
        "research.lab.noise_file.bars_again makes the noise bars from them")


def packed(ts: list) -> str:
    return " ".join("-" if t is None else str(round(t * TEN_THOUSANDTHS)) for t in ts)


def unpacked(text: str) -> list:
    return [None if one == "-" else int(one) / TEN_THOUSANDTHS for one in text.split()]


def digest(rows: dict) -> str:
    """The SHA-256 of the rows' names and values: of the values and not of the file, whose line ends git may change."""
    return hashlib.sha256("\n".join(f"{name}: {rows[name]}" for name in sorted(rows)).encode("ascii")).hexdigest()


def content(entry_id: str, index: str, run: int, seed: int, rows: dict, *, first: int) -> dict:
    """What the file holds. rows: {the row's name: its t values}. first: how many of them the 5% bar reads."""
    return {"what_it_is": WHAT, "entry": entry_id, "index": index, "run": run, "noise_seed": seed, "the_5_percent_bar_reads_the_first": first,
            "t_in_ten_thousandths": {name: packed(ts) for name, ts in rows.items()}}


def bars_again(saved: dict) -> dict:
    """{row: {"5%": the noise bar as research.lab.placebo.noise_bar gives it, "0.5%": the same where the row has Tier B's features}}
    from a saved file's content."""
    first, out = saved["the_5_percent_bar_reads_the_first"], {}
    for name, text in saved["t_in_ten_thousandths"].items():
        ts = unpacked(text)
        out[name] = {"5%": placebo.noise_bar(ts[:first])}
        if len(ts) > first:
            out[name]["0.5%"] = placebo.noise_bar(ts, placebo.TIER_B_SHARE)
    return out
