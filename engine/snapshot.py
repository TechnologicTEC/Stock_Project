"""
Dated snapshots of what the platform overwrites or deletes.

Every week the leaderboard for each index is overwritten, and headlines older
than about ten days are deleted (cache.prune_news). Neither can be rebuilt
later. `take_snapshot` copies them, with a few small things that change over
time, into one dated file per thing in a store outside the database.

What one snapshot holds (all dates and times are UTC):

    leaderboard/<date>.parquet      each name's score, rank, label and six factor
                                    scores, with when and by which code it was made
    members/<date>.parquet          that day's S&P 500 and S&P 400 lists
    recommendations/<date>.parquet  analyst recommendation counts by month
    profiles/<date>.parquet         name, sector, country, market cap
    headlines/<date>.parquet        headlines added since the last snapshot,
                                    with their web address and tone score
    fundamentals/<date>.parquet     the current values the live score read
    validation/<date>.parquet       the stored validation results
    runs/<date>.json                the manifest: rows, size and hash of every
                                    file, written last

The rules it keeps:

- It only reads the database. Every statement is a SELECT. Before the first
  read it checks that it is connected as the least-privilege role, in a
  transaction the database has made read-only, and stops if either is not so.
- A file is never overwritten. A date that already has a manifest is done.
- It fails loudly and saves what passed. A file fails when it is empty, when a
  leaderboard is under 90% of its index, or when a row count is under half of
  the last SAVED file of that kind. A failed file is not written and the run is
  not complete, but the files that passed are written: one empty pull must not
  cost that week's leaderboards. The manifest lists every skipped file and why.
- Headlines are the exception (10 Dec 2026). A headlines file with any rows is
  always written, because the nightly prune deletes headlines about ten days
  old and a file held back is lost for good. Its rate (rows a day since the
  last saved headlines file) is compared with the last saved file from a run on
  the SAME weekday, because headlines arrive in a weekly burst from the weekend
  screens: the Sunday run catches it and the Wednesday run never does. Under
  half of that rate, the file is still saved but listed in `flagged`, and the
  job goes red. With no earlier file from that weekday, the manifest says so
  and nothing is flagged.
- Headlines are picked up from the last headlines file that was saved, so a
  skipped run loses none.
- After writing, it reads every file back from the store and compares it with
  what it wrote. Only then is the manifest written, and read back too. A date
  with files but no manifest is a run that did not finish.

The module has no heavy imports (no screener, no pandas), so the job that runs
it installs little.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import text

from engine import universe

DATASET = "dataset"
THINGS = ("leaderboard", "members", "recommendations", "profiles", "headlines", "fundamentals", "validation")

# The bar the bots hold a leaderboard to before they trade on it
# (engine/bot/strategies/screener_common.MIN_MERGE_COVERAGE; a test keeps the two equal).
MIN_LEADERBOARD_COVERAGE = 0.90
# "Well below the last run's": under half. Wide on purpose: the counts move from
# week to week, and this is to catch a broken read, not a quiet week.
MIN_SHARE_OF_LAST_RUN = 0.5


class SnapshotError(RuntimeError):
    """The snapshot could not be taken, or could not be shown to be complete."""


# --------------------------------------------------------------------------
# Stores. Each can list its files, read one, and add new ones. None can
# overwrite.
# --------------------------------------------------------------------------

class FolderStore:
    """Files under a folder on disk. Used for a copy on a PC and by the tests."""

    def __init__(self, root) -> None:
        self.root = Path(root)

    def list_files(self) -> list[str]:
        if not self.root.is_dir():
            return []
        return sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file())

    def read(self, path: str) -> bytes:
        return (self.root / path).read_bytes()

    def write_new(self, files: dict[str, bytes], message: str) -> None:
        for path in files:
            if (self.root / path).exists():
                raise SnapshotError(f"{path} already exists in the store; nothing was written")
        for path, data in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_name(target.name + ".part")
            partial.write_bytes(data)
            os.replace(partial, target)


class HubStore:
    """A Hugging Face dataset. `token` should be a fine-grained token that can
    write to this one dataset and nothing else."""

    def __init__(self, repo_id: str, *, token: str, api=None) -> None:
        if api is None:
            from huggingface_hub import HfApi

            api = HfApi()
        self.repo_id, self.token, self.api = repo_id, token, api

    def list_files(self) -> list[str]:
        return sorted(self.api.list_repo_files(self.repo_id, repo_type=DATASET, token=self.token))

    def read(self, path: str) -> bytes:
        # A fresh download into a throwaway folder each time: a cached copy would
        # prove nothing about what the store holds.
        with tempfile.TemporaryDirectory() as folder:
            local = self.api.hf_hub_download(self.repo_id, path, repo_type=DATASET, token=self.token,
                                             force_download=True, cache_dir=folder)
            return Path(local).read_bytes()

    def write_new(self, files: dict[str, bytes], message: str) -> None:
        from huggingface_hub import CommitOperationAdd

        existing = set(self.list_files())
        for path in files:
            if path in existing:
                raise SnapshotError(f"{path} already exists in the store; nothing was written")
        self.api.create_commit(
            self.repo_id, [CommitOperationAdd(path_in_repo=path, path_or_fileobj=data) for path, data in files.items()],
            commit_message=message, repo_type=DATASET, token=self.token)


# --------------------------------------------------------------------------
# Files.
# --------------------------------------------------------------------------

def to_parquet(rows: list[dict]) -> bytes:
    """The rows as one Parquet file. Its columns are every key any row has:
    pyarrow on its own takes them from the first row only and drops the rest
    without a word, which would lose a factor only one index's rows carry."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    columns = list(dict.fromkeys(key for row in rows for key in row))
    buffer = io.BytesIO()
    pq.write_table(pa.Table.from_pylist([{c: row.get(c) for c in columns} for row in rows]), buffer,
                   compression="zstd")
    return buffer.getvalue()


def _table(data: bytes):
    """The file as a table, or None if it cannot be read."""
    import pyarrow.parquet as pq

    try:
        return pq.read_table(io.BytesIO(data))
    except Exception:  # noqa: BLE001 - any failure to parse means "cannot be read"
        return None


def parquet_rows(data: bytes) -> int | None:
    """How many rows the file holds, or None if it cannot be read."""
    table = _table(data)
    return None if table is None else table.num_rows


def _entry(data: bytes, rows: int) -> dict:
    return {"rows": rows, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


# --------------------------------------------------------------------------
# Reading the database. SELECT only.
# --------------------------------------------------------------------------

def expected_role() -> str:
    """The least-privilege role the jobs connect as (scripts/setup_app_role.py
    makes it, under the same APP_DB_ROLE setting)."""
    return (os.environ.get("APP_DB_ROLE") or "").strip() or "copilot_app"


def require_least_privilege(who: str, *, bypasses_row_security: bool, read_only: str, expected_role: str) -> None:
    """Stop the run unless it is connected as the least-privilege role, that role
    cannot bypass row-level security, and the transaction is read-only."""
    stopped = "The run was stopped before anything was read."
    if who != expected_role:
        raise SnapshotError(f"connected as {who}, not as {expected_role}. {stopped}")
    if bypasses_row_security:
        raise SnapshotError(f"{who} can bypass row-level security, so it is not the least-privilege role. {stopped}")
    if read_only != "on":
        raise SnapshotError(f"the transaction is not read-only. {stopped}")


@contextmanager
def read_only(engine):
    """A connection that cannot write, checked before it is handed over.

    On Postgres the transaction is made READ ONLY at the database, the same way
    scripts/check_app_role.py does it, and then three things are asserted
    (`require_least_privilege`): the role is the least-privilege one, it cannot
    bypass row-level security, and the transaction really is read-only. If any
    is not so, the run stops there.

    SQLite (the tests, a trial on a local file) has no roles and no such switch,
    so nothing can be asserted on it. Rolled back and closed on the way out, so
    nothing is left open."""
    conn = engine.connect()
    try:
        if engine.dialect.name == "postgresql":
            conn.execute(text("SET TRANSACTION READ ONLY"))
            who, bypasses = conn.execute(text(
                "select current_user, rolbypassrls or rolsuper from pg_roles where rolname = current_user")).one()
            state = conn.execute(text("show transaction_read_only")).scalar()
            require_least_privilege(who, bypasses_row_security=bool(bypasses), read_only=state,
                                    expected_role=expected_role())
        yield conn
    finally:
        conn.rollback()
        conn.close()


def _iso(value) -> str | None:
    """A stored time as text to the second. SQLite hands back text, Postgres a datetime."""
    if value is None:
        return None
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    return value.isoformat(timespec="seconds")


def _cache_rows(conn, prefix: str) -> list[tuple[str, object, str]]:
    """(the part of the key after the prefix, the decoded value, when it was stored)."""
    found = conn.execute(
        text("select cache_key, value_json, fetched_at from api_cache where cache_key like :pattern order by cache_key"),
        {"pattern": f"{prefix}:%"}).all()
    return [(key.split(":", 1)[1], json.loads(value), _iso(stored)) for key, value, stored in found]


def _leaderboards(conn) -> tuple[list[dict], dict]:
    rows, about = [], {}
    for uni, payload, stored in _cache_rows(conn, "leaderboard"):
        if uni not in universe.UNIVERSES or not isinstance(payload, dict):
            continue
        ranked = payload.get("rows") or []
        factors = list(dict.fromkeys(f for r in ranked for f in (r.get("factor_scores") or {})))
        for r in ranked:
            scores = r.get("factor_scores") or {}
            rows.append({"universe": uni, "generated_at": payload.get("generated_at"), "stored_at": stored,
                         "code_commit": payload.get("code_commit"), "ticker": r.get("ticker"), "name": r.get("name"),
                         "rank": r.get("rank"), "score": r.get("score"), "recommendation": r.get("recommendation"),
                         **{f"factor_{f}": scores.get(f) for f in factors}})
        about[uni] = {"generated_at": payload.get("generated_at"), "stored_at": stored,
                      "code_commit": payload.get("code_commit"), "rows": len(ranked),
                      "index_names": len(universe.tickers(uni)), "n_requested": payload.get("n_requested"),
                      "n_withheld": payload.get("n_withheld"), "n_no_sector": payload.get("n_no_sector")}
    return rows, about


def _members() -> list[dict]:
    return [{"universe": uni, "position": i, "ticker": ticker}
            for uni in universe.UNIVERSES for i, ticker in enumerate(universe.tickers(uni), start=1)]


def _coverage(read: list[str], written: set[str]) -> dict:
    """Names read against names written, with the ones left out by name. A name
    is left out when its stored record holds nothing usable; that must show."""
    return {"names_read": len(read), "names_written": len(written),
            "left_out": sorted(name for name in read if name not in written)}


def _recommendations(conn) -> tuple[list[dict], dict]:
    rows, read = [], []
    for ticker, months, stored in _cache_rows(conn, "reco"):
        read.append(ticker)
        for m in months if isinstance(months, list) else []:
            rows.append({"ticker": ticker, "stored_at": stored, "period": m.get("period"),
                         "strong_buy": m.get("strongBuy"), "buy": m.get("buy"), "hold": m.get("hold"),
                         "sell": m.get("sell"), "strong_sell": m.get("strongSell")})
    return rows, _coverage(read, {r["ticker"] for r in rows})


def _profiles(conn) -> tuple[list[dict], dict]:
    found = _cache_rows(conn, "profile")
    rows = [{"ticker": ticker, "stored_at": stored, "name": p.get("name"), "sector": p.get("sector"),
             "country": p.get("country"), "market_cap": p.get("market_cap"), "currency": p.get("currency"),
             "profile_json": json.dumps(p, sort_keys=True)}
            for ticker, p, stored in found if isinstance(p, dict)]
    return rows, _coverage([ticker for ticker, _, _ in found], {r["ticker"] for r in rows})


def _validation(conn) -> list[dict]:
    return [{"universe": uni, "stored_at": stored, "value_json": json.dumps(value, sort_keys=True)}
            for uni, value, stored in _cache_rows(conn, "universe_validation")]


def _headlines(conn, after_id: int | None) -> list[dict]:
    found = conn.execute(
        text("select id, ticker, headline, source, url, published_at, sentiment_score from news_cache "
             "where id > :after order by id"), {"after": after_id or 0}).all()
    return [{"id": i, "ticker": t, "headline": h, "source": s, "url": u, "published_at": _iso(p), "sentiment_score": score}
            for i, t, h, s, u, p, score in found]


# Finnhub's answer for a name is about 180 KB, nearly all of it a history block
# ("series") that the score does not read. Only the block of current values
# ("metric", about 4 KB) is asked for, so the job does not pull 200 MB out of
# the database on every run (measured 3 Dec 2026).
_METRIC_ONLY = {
    "sqlite": "json_extract(data_json, '$.metric')",
    "postgresql": "(data_json::jsonb -> 'metric')::text",
}


def _fundamentals(conn) -> tuple[list[dict], dict]:
    metric = _METRIC_ONLY.get(conn.dialect.name)
    if metric is None:
        raise SnapshotError(f"no way to read the current values on {conn.dialect.name}")
    found = conn.execute(text(
        f"select ticker, fetched_at, {metric} as metric_json from fundamentals_cache order by ticker")).all()
    rows = [{"ticker": t, "fetched_at": _iso(fetched), "metric_json": m} for t, fetched, m in found if m is not None]
    return rows, _coverage([t for t, _, _ in found], {r["ticker"] for r in rows})


# --------------------------------------------------------------------------
# One run.
# --------------------------------------------------------------------------

def _manifest_path(day: date) -> str:
    return f"runs/{day.isoformat()}.json"


def _file(thing: str, day) -> str:
    return f"{thing}/{day if isinstance(day, str) else day.isoformat()}.parquet"


class _History:
    """The manifests of earlier dates, newest first, read from the store only as
    far back as a question needs."""

    def __init__(self, files: list[str], before: date, store) -> None:
        days = []
        for path in files:
            if not path.startswith("runs/"):
                continue
            try:
                days.append(date.fromisoformat(path[len("runs/"):-len(".json")] if path.endswith(".json") else ""))
            except ValueError:
                raise SnapshotError(f"{path}: not a dated run manifest. Nothing was written: look at it first.") from None
        self._days = sorted((d for d in days if d < before), reverse=True)
        self._store, self._read = store, []

    def __iter__(self):
        for i, day in enumerate(self._days):
            if i == len(self._read):
                self._read.append(json.loads(self._store.read(_manifest_path(day))))
            yield self._read[i]

    def newest(self) -> dict | None:
        return next(iter(self), None)

    def last_saved(self, thing: str, also=lambda manifest: True) -> dict | None:
        """The newest earlier run that SAVED a file of this kind. A run that
        skipped it does not count, so a check is never measured against a miss."""
        return next((m for m in self if _file(thing, m["snapshot_date"]) in m["files"] and also(m)), None)


WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _check_headline_rate(rate: float | None, today: date, history: "_History", *,
                         accepted: bool) -> tuple[dict | None, str | None, str | None]:
    """Judge a SAVED headlines file's rate against the last saved one from a run
    on the same weekday. Returns (compared_with, note, reason it failed or None).

    Why the same weekday: headlines arrive in a weekly burst. The two weekend
    screens add ~26,000; the nightly warm-up ~1,000 a night (measured 10 Dec
    2026). The Sunday run catches the burst and the Wednesday run never does,
    so a Wednesday measured against a Sunday always looked broken. Why saved
    whatever the rate: the nightly prune deletes headlines about ten days old,
    so a file held back is lost for good. A low rate still makes the run red."""
    if rate is None:
        return None, "the first headlines file: nothing to compare with", None
    if accepted:
        return None, "a smaller count was accepted for this run", None
    day = WEEKDAYS[today.weekday()]
    last = history.last_saved("headlines", lambda m: date.fromisoformat(m["snapshot_date"]).weekday() == today.weekday()
                              and (m.get("headlines") or {}).get("rows_per_day"))
    if last is None:
        return None, f"no earlier headlines file from a {day} run to compare with", None
    compared = {"snapshot_date": last["snapshot_date"], "rows_per_day": last["headlines"]["rows_per_day"]}
    if rate >= MIN_SHARE_OF_LAST_RUN * compared["rows_per_day"]:
        return compared, None, None
    return compared, None, (f"{rate:.1f} rows a day, under half of the last {day} file's "
                            f"{compared['rows_per_day']:.1f} ({compared['snapshot_date']}). The file was saved.")


def take_snapshot(conn, store, *, now: datetime, code_commit: str | None,
                  allow_smaller: frozenset[str] | set[str] = frozenset()) -> dict:
    """Take the snapshot dated `now.date()` (UTC) and return its manifest.

    conn           a database connection; only SELECTs are sent on it
    store          where the files go (FolderStore or HubStore)
    code_commit    the commit of the code taking the snapshot
    allow_smaller  things whose "under half of the last saved file" check is
                   waived for this run, for a count that has really fallen

    A file that fails a check is left out and named in `manifest["skipped"]`
    with the reason; the rest are written and `manifest["complete"]` is False.
    A headlines file is written whatever its rate; one under half of the last
    same-weekday file's is named in `manifest["flagged"]` instead.
    Raises SnapshotError, having written no manifest, when the store itself
    cannot be trusted: a file read back differs, or one already there cannot be
    read.
    """
    unknown = sorted(set(allow_smaller) - set(THINGS))
    if unknown:
        raise SnapshotError(f"no such thing to accept a smaller count for: {', '.join(unknown)}")
    today = now.date()
    existing = store.list_files()
    if _manifest_path(today) in existing:
        return {**json.loads(store.read(_manifest_path(today))), "already_done": True}
    history = _History(existing, today, store)
    newest = history.newest()
    last_headlines = history.last_saved("headlines")
    after_id = last_headlines["headlines"]["max_id"] if last_headlines else None

    leaderboard, boards = _leaderboards(conn)
    recommendations, reco_coverage = _recommendations(conn)
    profiles, profile_coverage = _profiles(conn)
    fundamentals, fundamentals_coverage = _fundamentals(conn)
    rows = {"leaderboard": leaderboard, "members": _members(), "recommendations": recommendations,
            "profiles": profiles, "headlines": _headlines(conn, after_id),
            "fundamentals": fundamentals, "validation": _validation(conn)}

    # ---- checks. A file that fails is skipped with its reason; the rest go on.
    skipped: list[dict] = []

    def skip(thing: str, reason: str, part: str | None = None) -> None:
        skipped.append({"file": _file(thing, today), **({"part": part} if part else {}), "reason": reason})

    def too_small(count, last: dict | None, last_count, thing: str, unit: str = "rows") -> str | None:
        """The reason, if `count` is under half of the last saved file's."""
        if last is None or not last_count or thing in allow_smaller or count >= MIN_SHARE_OF_LAST_RUN * last_count:
            return None
        shown = (f"{count:.1f}", f"{last_count:.1f}") if isinstance(count, float) else (count, last_count)
        return f"{shown[0]} {unit}, under half of the last saved file's {shown[1]} ({last['snapshot_date']})"

    # The leaderboard file is judged one index at a time: a thin S&P 400 screen
    # must not cost the S&P 500's ranking.
    good_boards = {}
    for uni in universe.UNIVERSES:
        if uni not in boards:
            skip("leaderboard", "no leaderboard in the database", uni)
            continue
        have, want = boards[uni]["rows"], boards[uni]["index_names"]
        if have < MIN_LEADERBOARD_COVERAGE * want:
            skip("leaderboard", f"{have} of {want} names ({have / want:.1%}), under {MIN_LEADERBOARD_COVERAGE:.0%}", uni)
            continue
        last = history.last_saved("leaderboard", lambda m, uni=uni: uni in m.get("leaderboards", {}))
        reason = too_small(have, last, last["leaderboards"][uni]["rows"] if last else None, "leaderboard")
        if reason:
            skip("leaderboard", reason, uni)
            continue
        good_boards[uni] = boards[uni]
    rows["leaderboard"] = [r for r in leaderboard if r["universe"] in good_boards]

    days = (today - date.fromisoformat(last_headlines["snapshot_date"])).days if last_headlines else None
    per_day = len(rows["headlines"]) / days if days else None
    to_write = {}
    for thing in THINGS:
        count = len(rows[thing])
        if thing == "leaderboard":
            if count:                                # its failures are already listed, index by index
                to_write[thing] = rows[thing]
            continue
        if not count:
            skip(thing, "0 rows")
            continue
        if thing != "headlines":                     # headlines are always saved; their check comes after
            last = history.last_saved(thing)
            reason = too_small(count, last, last["files"][_file(thing, last["snapshot_date"])]["rows"] if last else None,
                               thing)
            if reason:
                skip(thing, reason)
                continue
        to_write[thing] = rows[thing]

    # ---- files: anything already there from a run that did not finish is kept, never overwritten
    data = {_file(thing, today): to_parquet(found) for thing, found in to_write.items()}
    expected = {_file(thing, today): len(found) for thing, found in to_write.items()}
    files, kept = {}, []
    for path in data:
        if path in existing:
            there = store.read(path)
            count = parquet_rows(there)
            if count is None:
                raise SnapshotError(f"{path}: already there and cannot be read. It was left as it is: look at it "
                                    "before running again.")
            files[path], kept = _entry(there, count), kept + [path]
    new = {path: blob for path, blob in data.items() if path not in existing}
    if new:
        store.write_new(new, f"snapshot {today.isoformat()}: data")

    # ---- read back what was written
    for path, blob in new.items():
        back = store.read(path)
        if back != blob or parquet_rows(back) != expected[path]:
            raise SnapshotError(f"{path}: read back differs from what was written. No manifest was written.")
        files[path] = _entry(blob, expected[path])

    # The next run starts after `max_id`, so it only moves when a headlines file
    # is saved, and it is the last id in the file that is STORED: a file kept
    # from an earlier attempt today holds fewer headlines than the database has
    # now, and those must not be skipped.
    headlines_path = _file("headlines", today)
    headlines = {"saved": headlines_path in files, "after_id": after_id, "max_id": None,
                 "days_since_last_saved": days, "rows_per_day": None, "compared_with": None, "note": None}
    flagged: list[dict] = []
    if headlines["saved"]:
        headlines["max_id"], headlines["rows_per_day"] = max(r["id"] for r in rows["headlines"]), per_day
        if headlines_path in kept:
            stored = _table(store.read(headlines_path))
            headlines["max_id"] = max(stored.column("id").to_pylist())
            headlines["rows_per_day"] = stored.num_rows / days if days else None
        headlines["compared_with"], headlines["note"], reason = _check_headline_rate(
            headlines["rows_per_day"], today, history, accepted="headlines" in allow_smaller)
        if reason:
            flagged.append({"file": headlines_path, "reason": reason})

    manifest = {
        "snapshot_date": today.isoformat(), "taken_at_utc": now.isoformat(timespec="seconds"),
        "snapshot_code_commit": code_commit, "previous_run": newest["snapshot_date"] if newest else None,
        "complete": not skipped, "skipped": skipped, "flagged": flagged,
        "leaderboards": good_boards, "members": {uni: len(universe.tickers(uni)) for uni in universe.UNIVERSES},
        "headlines": headlines,
        "coverage": {"fundamentals": fundamentals_coverage, "recommendations": reco_coverage,
                     "profiles": profile_coverage},
        "files": {path: files[path] for path in data},
    }
    if allow_smaller:
        manifest["smaller_counts_accepted_for"] = sorted(allow_smaller)
    if kept:
        manifest["kept_from_a_run_that_did_not_finish"] = kept
    encoded = json.dumps(manifest, indent=1, sort_keys=True).encode("utf-8")
    store.write_new({_manifest_path(today): encoded}, f"snapshot {today.isoformat()}: manifest")
    if store.read(_manifest_path(today)) != encoded:
        raise SnapshotError(f"{_manifest_path(today)}: read back differs from what was written.")
    return manifest
