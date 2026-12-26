"""
THE STANDING SECOND READING OF THE RETURNS' RULED DAYS (the owner, 27 Dec 2026, ruling EE on the review of the returns fixes). The review's fault 1: the four checks hold the
lab to its own tables, so a wrong day, ratio or close written into those tables passed all of them. Here each ruled day is held to a reading made apart from them.

THE SECOND READING (READINGS), a (key, day) in one of them only:
  the review's   research/reviews/returns/own_terms.csv, with the closes in results/own_closes.json (the company handed out) and results/own_days.json (the key's own). Its
                 files are not edited
  later events   returns_second_terms.csv and returns_second_closes.json beside this file, in the same form: made from the filing by a reader who was not shown the first
                 reading

TWO LAYERS
  differences    from the committed tables alone, so a test runs it in the hook: the same days on both sides; the new shares, the cash, the company handed out and its shares for
                 one old share; every close; and what the tables the price door reads do on the day to momentum's closes, to a share count, and to the returns where
                 days_as_ruled.csv rules them. It cannot see a factor the price files carry and no table names
  wrong_days     what the lab hands out on the day, through its doors, from the price files: returns, momentum and count, each held to what the event's kind should do. The files
                 are not in git, so this script writes results/returns_second_reading.json with the hashes of the tables it read; the test holds that result, and fails when
                 a table has changed since

WHAT EACH KIND SHOULD DO (by_its_kind), worked out from the second reading alone
  handed out         a holder's day in returns and in momentum; no share count, but for a reverse split of the same day
  a stock dividend, an exchange of shares     all three
  cash               the returns alone: momentum still shows the fall, as with every cash dividend

What it cannot see: a misreading both readers made, and an event neither knows of. No call is made, and nothing is joined to a signal.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_second_reading
"""
from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parents[1] / "reviews" / "returns"
RESULT = HERE / "results" / "returns_second_reading.json"
READINGS = ((REVIEW / "own_terms.csv", (REVIEW / "results" / "own_closes.json", REVIEW / "results" / "own_days.json")),
            (HERE / "returns_second_terms.csv", (HERE / "returns_second_closes.json",)))
EXACT, HELD = 1e-9, 5e-4                 # a term or a close; a day read off closes rounded to cents (as returns_b_every_key holds one)
FIGURES = ("returns", "momentum", "count")


@dataclass(frozen=True)
class Places:
    """Where the first reading and the tables the price door reads are."""
    ruled: Path
    terms: Path
    closes: tuple[Path, ...]             # the result files of the first closes pulled in Phase 2: a company's close, its parent's and the engine's factor
    fixes: Path
    no_list: Path
    days: Path


def places(files=None, *, ruled: Path | None = None, terms: Path | None = None, closes: tuple[Path, ...] | None = None) -> Places:
    """The lab's own, or those of a set of copies."""
    from research.lab import prices

    files = files or prices.default_files()
    return Places(ruled=ruled or HERE / "returns_b_ruled.csv", terms=terms or HERE / "returns_b_terms.csv", closes=closes or tuple(path for path in files.spin_off_factors if path.name.startswith("returns_")),
                  fixes=files.fixes, no_list=files.no_list, days=files.days_ruled)


def number(text: str) -> float:
    """0.8824, 1/3, 2.02/1.03119; nothing written is 0."""
    top, _, bottom = text.strip().partition("/")
    return float(top) / float(bottom or 1) if top else 0.0


def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _at(row: dict) -> tuple[str, date]:
    return row["key"], date.fromisoformat(row["day"])


def second(readings=None) -> dict[tuple[str, date], dict]:
    """{(key, day): the second reading of it}. An error: a (key, day) read twice; a company handed out with no close."""
    out: dict = {}
    for terms, closes in readings or READINGS:
        if not terms.is_file():
            continue                                                             # no event has been added since the review
        handed, own = {}, {}
        for path in closes:
            for one in json.loads(path.read_text(encoding="utf-8"))["each"]:
                if "close_by_answer" in one:                                      # the review's step 2: every answer on disk
                    handed[one["symbol"], one["day"]] = max(one["close_by_answer"].values())
                else:
                    own[_at(one)] = one
        for row in _rows(terms):
            at = _at(row)
            if at in out:
                raise ValueError(f"{at[0]} {at[1]}: read twice")
            close = own[at].get("handed_close") if (row["handed"], row["day"]) not in handed else handed[row["handed"], row["day"]]
            if bool(row["handed"]) != (close is not None):
                raise ValueError(f"{at[0]} {at[1]}: a company handed out with no close, or a close with no company")
            out[at] = {"form": row["form"], "new_shares": number(row["new_shares"]), "handed": row["handed"], "rate": number(row["for_one_old_share"]), "cash": number(row["cash"]),
                       "count": number(row["count_factor"]), "close_before": own[at]["close_before"], "close": own[at]["close"], "handed_close": close}
    return out


CANCELLED = {("AIV", date(2019, 2, 21)): "ruling FF, 27 Dec 2026: the shares paid and the reverse split cancel, so neither shows in momentum's closes or in the share count"}


def by_its_kind(one: dict, at: tuple | None = None) -> dict[str, float]:
    """What the lab should do on the day, by the event's kind: {"returns", "momentum", "count"}. `at` is the (key, day): one day is excepted by a ruling (CANCELLED), whose
    second reading holds the reverse split and not the shares paid beside it."""
    handed = one["rate"] * one["handed_close"] if one["handed"] else 0.0
    no_cash = one["new_shares"] * one["close"] + handed
    returns = no_cash / (one["close_before"] - one["cash"]) if one["form"] == "once" else (no_cash + one["cash"]) / one["close_before"]
    if at in CANCELLED:
        return {"returns": returns, "momentum": one["close"] / one["close_before"], "count": 1.0}
    return {"returns": returns, "momentum": no_cash / one["close_before"], "count": one["count"]}


def _pulled(where: Places) -> dict[tuple[str, date], dict]:
    """The entry with a factor for each event, from the results of the closes: one with none failed its check, or its event stayed out when it was pulled."""
    return {_at(one): one for path in where.closes for one in json.loads(path.read_text(encoding="utf-8"))["each"] if one["the_engines_spin_off_factor"] is not None}


def _tables(where: Places) -> tuple[dict, dict, dict, dict]:
    """The rows of the four tables the price door reads, by (key, day): the fixes, the spin-offs in no list, the days as ruled, and the engine's factors."""
    from research.lab import days_as_ruled, prices, split_lists

    fixes = {(key, row["day"]): row for key, rows in split_lists.read_fixes(where.fixes).items() for row in rows}
    no_list = {(key, row["day"]): row for key, rows in prices.read_no_list(where.no_list).items() for row in rows}
    days = {(key, row["day"]): row for key, rows in days_as_ruled.read_table(where.days).items() for row in rows}
    factors = {at: one["the_engines_spin_off_factor"] for at, one in _pulled(where).items()}
    return fixes, no_list, days, factors


def what_the_tables_do(at: tuple, one: dict, tables: tuple[dict, dict, dict, dict]) -> dict[str, float | None]:
    """The day as the tables make it, on the second reading's closes, for a price file that carries nothing no table names. returns is None where days_as_ruled.csv says nothing
    of the day: the file's own cash dividend is in it then, and the run on the price files holds it."""
    fixes, no_list, days, factors = tables
    fix, listed, ruled = fixes.get(at), no_list.get(at), days.get(at)
    kind = fix["price_series"] if fix else listed["price_series"] if listed else ""
    shares = number(kind[len("split "):].partition(" and ")[0]) if kind.startswith("split ") else fix["list_factor"] or 1.0 if fix and kind == "as is" else 1.0
    times = shares / (factors.get(at) or 1.0) if "spin-off factor" in kind else shares
    out = {"returns": None, "momentum": times * one["close"] / one["close_before"], "count": fix["count_scaling"] if fix and fix["count_scaling"] is not None else 1.0}
    if ruled:
        out["returns"] = times * (one["close"] / (one["close_before"] - ruled["cash"]) if ruled["kind"] == "once" else (ruled["new_shares"] * one["close"] + ruled["cash"]) / one["close_before"])
    return out


def differences(where: Places, other: dict) -> list[str]:
    """Every place where the first reading, or what the tables made from it do, is not the second reading's. [] where they agree throughout."""
    ruled, tables = {_at(row): row for row in _rows(where.ruled)}, _tables(where)
    terms = {_at(row): row for row in _rows(where.terms) if row["goes_in"] == "yes"}
    closes = _pulled(where)
    out = []
    for at in sorted(set(ruled) | set(other), key=lambda at: (at[0], at[1])):
        name = f"{at[0]} {at[1]}"
        if at not in other or at not in ruled:
            out.append(f"{name}: " + ("ruled, and nobody read it a second time" if at in ruled else "read a second time, and not ruled on that day"))
            continue
        row, one = ruled[at], other[at]
        pairs = [("the new shares", number(row["new_shares"]), one["new_shares"]), ("the cash", number(row["cash"]), one["cash"])]
        if row["how"] == "handed out":
            if at not in terms or at not in closes:
                out.append(f"{name}: handed out, with no terms or no close")
                continue
            held = closes[at]
            if len({terms[at]["symbol"], held["symbol"], one["handed"]}) > 1:
                out.append(f"{name}: the company handed out is {terms[at]['symbol']}, its close is of {held['symbol']}, and the second reading has {one['handed'] or 'none'}")
            pairs += [("what is handed out for one old share", number(terms[at]["rate_after_the_day"]) * number(row["new_shares"]), one["rate"]), ("the close of the company handed out", held["the_check"]["close_on_the_day"], one["handed_close"]),
                      ("the close the day before", held["the_series"]["close_as_traded_the_day_before"], one["close_before"]), ("the close on the day", held["the_series"]["close_as_traded_on_the_day"], one["close"])]
        elif one["handed"]:
            out.append(f"{name}: the second reading has {one['handed']} handed out, and the ruled row nothing")
        if row["how"] != "handed out" and one["cash"] and row["how"] != one["form"]:
            out.append(f"{name}: the dividend is ruled {row['how']!r} and the second reading has {one['form']!r}")
        does, should = what_the_tables_do(at, one, tables), by_its_kind(one, at)
        pairs += [("the returns", does["returns"], should["returns"]), ("momentum", does["momentum"], should["momentum"]), ("the share count", does["count"], should["count"])]
        out += [f"{name}: {what} {first:.6f} and the second reading {then if then is None else round(then, 6)}" for what, first, then in pairs if first is not None and (then is None or abs(first - then) > EXACT * max(1.0, abs(then)))]
    return out


def wrong_days(lab: dict, other: dict) -> list[str]:
    """Where a day the lab hands out is not what the event's kind should do. lab {(key, day): {"returns", "momentum", "count"}}."""
    out = []
    for at, one in sorted(other.items()):
        if at not in lab:
            out.append(f"{at[0]} {at[1]}: the lab has no such day")
            continue
        should = by_its_kind(one, at)
        out += [f"{at[0]} {at[1]}: {name} {float('nan') if lab[at][name] is None else lab[at][name]:.5f} where its kind gives {should[name]:.5f}" for name in FIGURES
                if lab[at][name] is None or abs(lab[at][name] - should[name]) > (EXACT if name == "count" else HELD)]
    return out


def lab_days(wanted: set[tuple[str, date]]) -> dict[tuple[str, date], dict]:
    """The lab's three figures on each day, through its doors."""
    from research.workstreams.phase_2.returns_b_every_key import of_key

    out = {}
    for key in sorted({key for key, _ in wanted}):
        out |= {(key, day): dict(zip(FIGURES, figures)) for _, day, *figures in of_key(key) if (key, day) in wanted}
    return out


def hashes(where: Places) -> dict[str, str]:
    """The hash of each table's text, whatever its line endings, by the file's name."""
    paths = [where.ruled, where.terms, *where.closes, where.fixes, where.no_list, where.days, *(path for terms, closes in READINGS for path in (terms, *closes) if path.is_file())]
    return {path.name: hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest() for path in paths}


def main() -> None:
    from research.lab import engine_pin, results

    where, other = places(), second()
    lab = lab_days(set(other))
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "tables": hashes(where), "ruled_days": len(other), "differences": differences(where, other), "wrong_days": wrong_days(lab, other),
           "each": [{"key": at[0], "day": at[1], "the_lab": lab.get(at), "by_its_kind": by_its_kind(one, at)} for at, one in sorted(other.items())]}
    print({name: out[name] for name in ("ruled_days", "differences", "wrong_days")})
    print(results.write_new(RESULT, out, default=str).name, "HOLDS" if not out["differences"] and not out["wrong_days"] else "DOES NOT HOLD")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
