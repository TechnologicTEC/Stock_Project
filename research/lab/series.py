"""
Rulings on a price series.

A series that came back for a ticker is not always one company's. A ticker can
pass to another company (PAY was VeriFone's until 2018 and is Paymentus's from
2021), and a company's history can come back in two pieces (Bemis). A ruling
says, for one name, which bars are its own and why; the rulings themselves are
data, each with its evidence (research/workstreams/phase-1/series_rulings.csv).

These functions only apply a ruling or list what needs one. They read dates,
and, to tell whether two files hold the same instrument, the close and volume
of the SAME day in both. They never compare two days, so they read no price
change and no return.
"""
from __future__ import annotations

from datetime import date


def own_days(days: list[date], *, not_before: date | None = None, not_after: date | None = None) -> list[date]:
    """The days that are the company's own under a ruling."""
    return [day for day in days if (not_before is None or day >= not_before)
            and (not_after is None or day <= not_after)]


def joined(one: list[list], other: list[list]) -> list[list]:
    """Two pieces of one company's history as one series in date order. Rows
    are [date text, ...]. Pieces that share a day are not joined: which close
    is right would be a guess."""
    shared = sorted({row[0] for row in one} & {row[0] for row in other})
    if shared:
        raise ValueError(f"the two pieces share {len(shared)} day(s), first {shared[0]}: not joined")
    return sorted(one + other, key=lambda row: row[0])


def compared(one: dict, other: dict) -> dict:
    """Two files' bars on the days they share. A bar is {day text: (close,
    volume)}. Files that hold the same bars on shared days hold one
    instrument's history there; files that differ hold two. The same day in two
    files is compared, never two days: no price change is read."""
    shared = sorted(set(one) & set(other))
    same = [day for day in shared if one[day] == other[day]]
    differ = [day for day in shared if one[day] != other[day]]
    return {"shared_days": len(shared), "same": len(same),
            "first_same": same[0] if same else None, "last_same": same[-1] if same else None,
            "differ": len(differ),
            "first_differ": differ[0] if differ else None, "last_differ": differ[-1] if differ else None}


def on_another_base(later: dict, earlier: dict, *, expected_factor: float, factor_tolerance: float = 0.0005,
                    close_tolerance: float = 0.015) -> dict:
    """Are two pulls of one name's fully adjusted closes the same series on two
    bases? (Registry phase-1.yaml, P1-C1; the owner, 4 Dec 2026.)

    A fully adjusted close depends on the day it is asked for: once a dividend
    has gone ex, every earlier close is scaled by one factor and rounded to
    cents again. `later` and `earlier` are {day text: close} from the two
    pulls; `expected_factor` is the factor the confirmed dividend implies.

    Both must hold for "passes":
      constant_matches  the constant between the series (the sum of the later
                        pull's closes over the shared days, divided by the
                        earlier pull's) is within `factor_tolerance` of
                        `expected_factor`
      days_over == 0    on every shared day the later close is that constant
                        times the earlier close, within `close_tolerance`
    Each close is compared with the SAME day's close in the other pull, so no
    price change is read."""
    shared = sorted(set(later) & set(earlier))
    if not shared:
        raise ValueError("the two pulls share no day: there is nothing to compare")
    constant = sum(later[day] for day in shared) / sum(earlier[day] for day in shared)
    gaps = {day: abs(later[day] - constant * earlier[day]) for day in shared}
    worst = max(shared, key=gaps.get)
    over = sum(gap > close_tolerance + 1e-9 for gap in gaps.values())
    matches = abs(constant - expected_factor) <= factor_tolerance + 1e-12
    return {"shared_days": len(shared), "constant": constant, "expected_factor": expected_factor,
            "constant_matches": matches, "largest_gap": gaps[worst], "day_of_largest_gap": worst,
            "days_over": over, "passes": matches and over == 0}


def files_sharing_bars(files: dict[str, dict], *, at_least: int) -> list[dict]:
    """Pairs of files that hold the same bar (day, close and volume) on at
    least `at_least` days, most shared first. This is how one company's bars
    filed under another name show up (today's DD file held Dow Chemical's)."""
    holders: dict[tuple, list[str]] = {}
    for name, bars in files.items():
        for day, bar in bars.items():
            holders.setdefault((day, bar), []).append(name)
    days_by_pair: dict[tuple[str, str], list[str]] = {}
    for (day, _), names in holders.items():
        if len(names) < 2:
            continue
        names = sorted(names)
        for i, one in enumerate(names):
            for other in names[i + 1:]:
                days_by_pair.setdefault((one, other), []).append(day)
    found = [{"one": one, "other": other, "same": len(days), "first_same": min(days), "last_same": max(days)}
             for (one, other), days in days_by_pair.items() if len(days) >= at_least]
    return sorted(found, key=lambda pair: (-pair["same"], pair["one"], pair["other"]))


def stretches(days: list[date], *, longer_than_days: int) -> list[list[date]]:
    """A series' traded days cut wherever more than `longer_than_days` calendar
    days pass with no bar. The bankruptcy-gap rule (the owner, 4 Dec 2026; registry
    phase_1_decisions, bankruptcy_gaps): no return is carried across such a
    gap, the name is gone at its last bar before it, and the bars after it are
    never joined on. So each stretch stands alone."""
    out: list[list[date]] = []
    for day in sorted(days):
        if out and (day - out[-1][-1]).days <= longer_than_days:
            out[-1].append(day)
        else:
            out.append([day])
    return out


def _traded_days(rows: list[list]) -> list[date]:
    """Days with volume above zero. A padded bar with no volume is not trading."""
    return sorted(date.fromisoformat(row[0]) for row in rows if row[2] and row[2] > 0)


def _bound(text: str | None) -> date | None:
    return date.fromisoformat(text) if text else None


def pieces_for(key: str, *, piece_rows: list[dict], ruling: dict | None, load) -> list[dict]:
    """The pieces one name's bars came in, ready for `own_stretches`.

    piece_rows  this name's rows of price_pieces.csv, or [] if it has none
    ruling      this name's row of series_rulings.csv, or None
    load        load(piece, key) -> the raw file a pull saved for the name
                ("first" or "earlier"), or None if there is none

    A name with piece rows is built from them, and they replace any ruling on
    the first pull's file. A name without them is the first pull's file, with
    its ruling's bounds if it has one. An earlier piece is read from the
    earlier pull's file; where that pull saved no raw file, from the first
    file's second answer ("other_rows"), which is how Bemis was saved.
    A name with no file at all has no piece. A piece row whose file is missing
    is an error: a shorter series would look like a company that stopped
    trading."""
    first = load("first", key)
    if not piece_rows:
        if first is None:
            return []
        bounds = ruling or {}
        return [{"piece": "first", "days": _traded_days(first["rows"]), "not_before": _bound(bounds.get("not_before")),
                 "not_after": _bound(bounds.get("not_after")), "link": ""}]
    out = []
    for row in piece_rows:
        if row["piece"] == "first":
            rows = first["rows"] if first else None
        else:
            earlier = load("earlier", key)
            rows = earlier["rows"] if earlier else (first or {}).get("other_rows")
        if rows is None:
            raise FileNotFoundError(f"{key}: price_pieces.csv names a {row['piece']} piece, and no file holds it")
        out.append({"piece": row["piece"], "days": _traded_days(rows), "not_before": _bound(row.get("not_before")),
                    "not_after": _bound(row.get("not_after")), "link": row.get("link") or ""})
    return out


# Links shown to be the same shares: a return may cross them (the owner, 4 Dec 2026; registry
# phase_1_decisions, joins_between_two_files). "shown by a filing": the company's own filing says one
# share became one share with nothing handed out to shareholders at the join.
JOINED = ("exact", "checked on price", "shown by a filing")
NOT_ONE_FOR_ONE = "not one for one"         # a filing shows an exchange ratio, or something handed out at the join
PASSED_ON = "passed to a company handed out"        # the member's ticker went to a company it handed out; it trades on under another key


def own_stretches(pieces: list[dict], *, gap_days: int) -> list[dict]:
    """One name's own bars, from the pieces its price files came in, as
    stretches in date order.

    pieces   [{"piece", "days", "not_before", "not_after", "link"}]: the traded
             days of one file, the ruling on which of them are the name's own,
             and how the piece meets the next one (price_pieces.csv):
             "exact" (the two files hold the same bars on shared days),
             "checked on price", "shown by a filing" (one share for one,
             nothing handed out), "never" (another company follows), "not one
             for one" (a filing shows a ratio or a hand-out), "passed to a
             company handed out" (the member's ticker went to a company it
             handed out and the member trades on under another key: Alcoa
             Inc., November 2016), or anything else, which is read as not
             ruled.

    Each stretch is {"piece", "first", "last", "days", "ends", "why", "link"};
    `link` is the kind of link where it joins the next, else "". `ends`:
      "joins the next"   the next stretch is the same shares; a return may cross
      "gone"             the name is gone at this stretch's last bar: a gap of
                         more than `gap_days`, or another company follows
      "not ruled"        nobody has ruled how it meets the next: no return may
                         cross, and none may be invented
      "no return across" ruled: the join is not one share for one, or the
                         ticker passed to a company the member handed out,
                         so no return crosses it; the name is not gone
      "end of the bars"  the last stretch
    A gap of more than `gap_days` is a gap whatever a link says."""
    own = []
    for piece in pieces:
        days = own_days(sorted(piece["days"]), not_before=piece.get("not_before"), not_after=piece.get("not_after"))
        if not days:
            raise ValueError(f"the {piece['piece']} piece has no bar of its own under its ruling")
        own.append((days, piece))
    own.sort(key=lambda item: item[0][0])
    for (one, _), (other, _) in zip(own, own[1:]):
        if other[0] <= one[-1]:
            raise ValueError(f"two pieces overlap: one runs to {one[-1]} and the next starts {other[0]}")
    out = []
    for i, (days, piece) in enumerate(own):
        runs = stretches(days, longer_than_days=gap_days)
        for j, run in enumerate(runs):
            following = runs[j + 1][0] if j < len(runs) - 1 else (own[i + 1][0][0] if i < len(own) - 1 else None)
            link = piece.get("link") or ""
            if following is None:
                ends, why = "end of the bars", ""
            elif (following - run[-1]).days > gap_days:
                ends, why = "gone", f"a gap of {(following - run[-1]).days} days with no traded bar, to {following}"
            elif link in JOINED:
                ends, why = "joins the next", f"the link to the next piece: {link}"
            elif link == "never":
                ends, why = "gone", "the bars that follow are another company's"
            elif link == NOT_ONE_FOR_ONE:
                ends, why = "no return across", ("the company's filing shows the join is not one share for one, or "
                                                 "that something was handed out at it")
            elif link == PASSED_ON:
                # The owner, 7 Dec 2026: one rule for a pass. The member did not stop trading, so it is not "gone"
                # and a hold that contains the day is not cut short at the last bar: it has no return.
                ends, why = "no return across", ("the ticker passed to a company the member handed out; the bars that "
                                                 "follow are that company's and the member trades on under another key")
            else:
                ends, why = "not ruled", "how this piece meets the next has not been ruled on"
            out.append({"piece": piece["piece"], "first": run[0], "last": run[-1], "days": run, "ends": ends, "why": why,
                        "link": link if ends == "joins the next" else ""})
    return out


def gaps(days: list[date], *, longer_than_days: int, starting_before: date | None = None) -> list[dict]:
    """Stretches with no traded bar longer than `longer_than_days` calendar
    days, longest first. A long gap inside a series is how a ticker that
    passed from one company to another shows up."""
    found = [{"days": (b - a).days, "last_bar_before": a.isoformat(), "first_bar_after": b.isoformat()}
             for a, b in zip(days, days[1:])
             if (b - a).days > longer_than_days and (starting_before is None or a < starting_before)]
    return sorted(found, key=lambda gap: -gap["days"])
