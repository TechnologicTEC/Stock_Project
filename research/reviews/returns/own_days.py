"""
THE REVIEW OF THE RETURNS FIXES: THE REVIEWER'S OWN DAYS (steps 1 to 4 of method.md). Its own arithmetic on the price files as the pulls wrote them. It imports
nothing of the lab's but where the data folder is: no door, no table of fixes, no factor. Every figure is a LEVEL on two days that follow each other.

  look      for each ruled day: the closes as traded the day before and on the day, and the key's move against the middle move of every key, on the two days
            before, the day and the two days after. A hand-out or a dividend shows as a fall against the market on its first day without it
  closes    step 2: for each company handed out, its close on the day in every answer on disk, the bars before the day, the day's volume and open, and the
            closes of the next five days
  days      step 4: a holder's day, the day with no cash in it and the share-count factor, from own_terms.csv and the closes as traded, written to
            results/own_days.json for the comparison with what the lab hands out

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.returns.own_days look|closes|days
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RULED = HERE.parents[1] / "workstreams" / "phase_2" / "returns_b_ruled.csv"
TERMS = HERE / "own_terms.csv"
T2, T1 = date(2017, 9, 5), date(2024, 5, 28)            # the first days of two days to settle, and of one


def number(text: str) -> float:
    """A number as a filing writes it: 0.8824, 1/3, 68/1000, 2.02/1.03119. Nothing written is nothing: 0."""
    top, _, bottom = text.strip().partition("/")
    return float(top) / float(bottom or 1) if top else 0.0


def holders_day(close_before: float, close: float, *, new_shares: float = 1.0, handed=(), cash: float = 0.0) -> float:
    """What one old share became by the close, over the close before. new_shares: what one old share is in shares after the day. handed: [(shares of the company
    handed out for ONE OLD share, its close on the day)]. cash: dollars for one old share."""
    return (new_shares * close + sum(rate * its_close for rate, its_close in handed) + cash) / close_before


def vendors_day(close_before: float, close: float, *, new_shares: float = 1.0, cash: float = 0.0) -> float:
    """The vendor's way with a cash dividend: the close over the close before less the dividend."""
    return new_shares * close / (close_before - cash)


def ex_day(record_day: date, days: list[date]) -> date:
    """The first day without an ordinary dividend, counted back from its record day over trading days: two before it while a trade took three days to settle,
    one from 5 Sep 2017, the record day itself from 28 May 2024."""
    back = 2 if record_day < T2 else 1 if record_day < T1 else 0
    earlier = [day for day in sorted(days) if day <= record_day]
    if earlier[-1] != record_day:
        raise ValueError(f"{record_day} is not a trading day")
    return earlier[-1 - back]


def against(day: float, middle: float) -> float:
    """A key's day against the middle day of every key, in points."""
    return (day / middle - 1.0) * 100.0


def data() -> Path:
    from research.lab import paths

    return paths.raw("alpaca", "phase1_2016").parent


def bars(key: str, *, pull: str = "phase1_2016", kind: str = "raw") -> dict[date, tuple]:
    """{day: (close, volume)} of one price file as the pull wrote it; {} where there is none."""
    path = data() / pull / kind / f"{key}.json"
    if not path.is_file():
        return {}
    return {date.fromisoformat(row[0]): tuple(row[1:]) for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[1]}


def own_bars(key: str, day: date) -> dict[date, tuple]:
    """The file that holds the day: the first pull's, or else the earlier-ticker pull's."""
    first = bars(key)
    return first if day in first else bars(key, pull="phase1_2016_earlier")


def ruled_days() -> list[tuple[str, date]]:
    with open(RULED, encoding="utf-8", newline="") as handle:
        return [(row["key"], date.fromisoformat(row["day"])) for row in csv.DictReader(handle)]


def middle_moves(wanted: set[date]) -> dict[date, float]:
    """{day: the middle value, over every key with a bar that day and the trading day before, of the close as traded over the close before}."""
    moves: dict[date, list[float]] = {day: [] for day in wanted}
    for path in sorted((data() / "phase1_2016" / "raw").glob("*.json")):
        if path.name == "MANIFEST.json":
            continue
        rows = [row for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[1]]
        for before, row in zip(rows, rows[1:]):
            day = date.fromisoformat(row[0])
            if day in moves:
                moves[day].append(row[1] / before[1])
    return {day: median(values) for day, values in moves.items() if values}


def around(days: list[date], day: date, back: int, on: int) -> list[date]:
    at = days.index(day)
    return days[max(0, at - back):at + on + 1]


def look() -> None:
    events = ruled_days()
    series = {(key, day): own_bars(key, day) for key, day in events}
    wanted = {one for (key, day), rows in series.items() for one in around(sorted(rows), day, 3, 3)}
    middle = middle_moves(wanted)
    print("key    day         close before, on the day   as traded | against the market, in points: d-2  d-1  [day]  d+1  d+2")
    for key, day in events:
        rows = series[(key, day)]
        days = sorted(rows)
        near = around(days, day, 2, 2)
        cells = []
        for one in near:
            before = days[days.index(one) - 1]
            cells.append(f"{'[' if one == day else ''}{against(rows[one][0] / rows[before][0], middle[one]):+.1f}{']' if one == day else ''}")
        before = days[days.index(day) - 1]
        print(f"{key:6} {day} {rows[before][0]:9.2f} {rows[day][0]:9.2f} {(rows[day][0] / rows[before][0] - 1) * 100:+7.1f}% | {'  '.join(cells)}")


def window(first: str, last: str, keys: list[str]) -> None:
    """The closes as traded of some keys between two days, side by side, with each one's move against the middle move of every key."""
    start, end = date.fromisoformat(first), date.fromisoformat(last)
    series = {key: {day: row for day, row in (bars(key) or bars(key, pull="phase1_2016_earlier")).items()} for key in keys}
    days = sorted({day for rows in series.values() for day in rows if start <= day <= end})
    middle = middle_moves(set(days))
    print("day        middle " + " ".join(f"{key:>16}" for key in keys))
    for day in days:
        cells = []
        for key in keys:
            rows, mine = series[key], sorted(series[key])
            if day not in rows:
                cells.append(f"{'-':>16}")
                continue
            before = mine[mine.index(day) - 1] if mine.index(day) else None
            move = f"{against(rows[day][0] / rows[before][0], middle[day]):+6.1f}" if before else "      "
            cells.append(f"{rows[day][0]:9.2f} {move}")
        print(day, f"{(middle[day] - 1) * 100:+5.1f}%", " ".join(cells))


def answers(symbols: list[str]) -> None:
    """Every saved answer for a company handed out: the bars of the pull of 26 Dec 2026, as [day, close, volume, open]."""
    folder = data() / "phase2_returns_first_closes"
    for symbol in symbols:
        for path in sorted(folder.glob(f"{symbol}.*.json")):
            body = json.loads(path.read_text(encoding="utf-8"))
            print(path.name, body["asked_from"], body["asked_to"], "asof", body["asof"], "|", " ".join(f"{row[0][5:]}:{row[1]}/{row[2] / 1e6:.2f}m/o{row[3]}" for row in body["rows"]))


def listed(keys: list[str]) -> None:
    """What the vendor's saved lists hold for some keys: each cash dividend (the first day without it, the rate) and each typed event."""
    folder = data() / "corporate_actions"
    for path in sorted(folder.glob("cash_dividends*2016-01-01*.json")) + sorted(folder.glob("typed*.json")):
        body = json.loads(path.read_text(encoding="utf-8"))
        rows = body["rows"] if "rows" in body else [dict(one, kind=kind) for kind, some in body["corporate_actions"].items() for one in some]
        for key in keys:
            mine = sorted(((str(row.get("ex_date") or row.get("process_date")), row) for row in rows if key in (row.get("symbol"), row.get("source_symbol"), row.get("old_symbol"), row.get("new_symbol"))), key=lambda one: one[0])
            if "typed" in path.name:
                print(key, "typed:", " ; ".join(f"{day} {row.get('kind', '')} " + " ".join(f"{name}={row[name]}" for name in ("rate", "new_rate", "old_rate", "source_rate", "new_symbol", "source_symbol") if row.get(name) is not None) for day, row in mine))
            else:
                large = [(day, row) for day, row in mine if row["rate"] >= 0.5 or row.get("special")]           # the ordinary quarterly ones are counted, not shown
                print(key, path.name[:28], ":", len(mine), "in all; of 0.50 or more, or special:", " ".join(f"{day}={row['rate']}{'s' if row.get('special') else ''}" for day, row in large))


def terms() -> list[dict]:
    with open(TERMS, encoding="utf-8", newline="") as handle:
        return [{**row, "day": date.fromisoformat(row["day"])} for row in csv.DictReader(handle)]


def handed_sources(symbol: str) -> dict[str, dict[date, tuple]]:
    """Every answer on disk for a company handed out: {where: {day: (close, volume, open or None)}}. The lab's own price file of the company where it is one of
    its keys, and the answers of the pull of 26 Dec 2026."""
    out = {}
    key_file = bars(symbol)
    if key_file:
        out["key file"] = {day: (row[0], row[1], None) for day, row in key_file.items()}
    for path in sorted((data() / "phase2_returns_first_closes").glob(f"{symbol}.*.json")):
        out[path.name.split(".")[-2] + " answer"] = {date.fromisoformat(row[0]): (row[1], row[2], row[3]) for row in json.loads(path.read_text(encoding="utf-8"))["rows"]}
    return out


def handed_close(symbol: str, day: date) -> float:
    """The company's close on the day, which every answer on disk must give alike. None on disk, or two that differ, is an error."""
    found = {where: rows[day][0] for where, rows in handed_sources(symbol).items() if day in rows}
    if not found or max(found.values()) - min(found.values()) > 1e-9:
        raise ValueError(f"{symbol} {day}: the answers on disk give {found}")
    return next(iter(found.values()))


def closes() -> list[dict]:
    """Step 2. One row for each company handed out on a ruled day."""
    out = []
    for row in terms():
        if not row["handed"] or row["key"] == "TNL":
            continue
        day, sources = row["day"], handed_sources(row["handed"])
        on_the_day = {where: rows[day][0] for where, rows in sources.items() if day in rows}
        widest = max(sources.values(), key=len)
        days = sorted(widest)
        earlier, later = [one for one in days if one < day], [one for one in days if one > day][:5]
        one = {"key": row["key"], "day": day, "symbol": row["handed"], "close_by_answer": on_the_day, "answers_agree": len(set(on_the_day.values())) == 1,
               "first_bar": days[0], "bars_before_the_day": len(earlier), "of_them_with_volume": sum(widest[d][1] > 0 for d in earlier),
               "last_close_before": widest[earlier[-1]][0] if earlier else None, "volume_on_the_day": widest[day][1], "middle_volume_of_the_next_five": median(widest[d][1] for d in later) if later else None,
               "open": next((rows[day][2] for rows in sources.values() if day in rows and rows[day][2] is not None), None), "next_five_closes": [widest[d][0] for d in later]}
        out.append(one)
        print(f"{one['key']:5} {day} {one['symbol']:6} close {'/'.join(f'{value:g}' for value in on_the_day.values()):22} agree={one['answers_agree']!s:5} first bar {one['first_bar']} before {one['bars_before_the_day']:4} (vol>0: {one['of_them_with_volume']:4}) "
              f"last before {one['last_close_before']} vol {one['volume_on_the_day'] / 1e6:6.2f}m next5 {(one['middle_volume_of_the_next_five'] or 0) / 1e6:5.2f}m open {one['open']} next {one['next_five_closes']}")
    return out


def days() -> list[dict]:
    """Step 4. Each ruled day by the reviewer's own arithmetic, from own_terms.csv and the closes as traded."""
    out = []
    for row in terms():
        rows = own_bars(row["key"], row["day"])
        mine = sorted(rows)
        before = mine[mine.index(row["day"]) - 1]
        close_before, close = rows[before][0], rows[row["day"]][0]
        new_shares, cash = number(row["new_shares"]), number(row["cash"])
        handed = [(number(row["for_one_old_share"]), handed_close(row["handed"], row["day"]))] if row["handed"] else []
        holder = holders_day(close_before, close, new_shares=new_shares, handed=handed, cash=cash)
        out.append({"key": row["key"], "day": row["day"].isoformat(), "form": row["form"], "the_day_before": before.isoformat(), "close_before": close_before, "close": close,
                    "handed_close": handed[0][1] if handed else None, "a_holders_day": holder,
                    "as_ruled": vendors_day(close_before, close, new_shares=new_shares, cash=cash) if row["form"] == "once" else holder,
                    "with_no_cash_in_it": holders_day(close_before, close, new_shares=new_shares, handed=handed), "count_factor": number(row["count_factor"])})
    return out


def write(name: str, rows: list[dict]) -> None:
    from research.lab import results

    print(results.write_new(HERE / "results" / f"{name}.json", {"what_it_is": __doc__, "each": rows}, default=str).name, len(rows), "rows")


def main(argv: list[str]) -> None:
    if argv[0] in ("closes", "days"):
        write(f"own_{argv[0]}", {"closes": closes, "days": days}[argv[0]]())
        return
    {"look": look, "window": lambda: window(argv[1], argv[2], argv[3:]), "answers": lambda: answers(argv[1:]), "listed": lambda: listed(argv[1:])}[argv[0]]()


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main(sys.argv[1:])
