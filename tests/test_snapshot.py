"""
The snapshot job (engine/snapshot.py, scripts/snapshot_data.py).

Every week the platform overwrites its leaderboards and deletes old headlines.
The job copies them, read-only, to dated files that are never overwritten.

These tests run the real code against the test database and a real folder
store. Shapes of the stored payloads are the production ones as read on
3 Dec 2026 (a leaderboard row, a `reco:` list, a `profile:` dict, Finnhub's
`metric` and `series` blocks).
"""
from __future__ import annotations

import hashlib
import inspect
import io
import json
from datetime import datetime, timedelta

import pyarrow.parquet as pq
import pytest
from sqlalchemy import event

from db import session as db_session
from db.models import ApiCache, FundamentalsCache, NewsCache
from engine import snapshot, universe

# Everything is dated in UTC. The Monday 4:30am NZ run is Sunday 15:30 UTC.
NOW = datetime(2026, 12, 6, 15, 30, 5)
FACTORS = ("valuation", "growth", "profitability", "momentum", "sentiment", "analyst_confidence")


# --------------------------------------------------------------------------
# Seeding the test database with what production holds.
# --------------------------------------------------------------------------

def _leaderboard(uni: str, *, names=None, generated_at="2026-12-06", code_commit="abc1234") -> dict:
    names = list(universe.tickers(uni)) if names is None else names
    rows = [{"ticker": t, "name": f"{t} Inc", "score": 80.0 - i * 0.1, "recommendation": "Buy",
             "factor_scores": {f: 50.0 + j for j, f in enumerate(FACTORS)}, "rank": i + 1}
            for i, t in enumerate(names)]
    payload = {"universe": uni, "generated_at": generated_at, "n_scored": len(rows),
               "n_requested": len(universe.tickers(uni)), "n_no_sector": 0, "n_withheld": 0,
               "withheld": [], "stale_price": [], "rows": rows}
    if code_commit:
        payload["code_commit"] = code_commit
    return payload


def _seed(*, tickers=("AAPL", "MSFT", "KO"), headlines=6, leaderboards=None, skip=()) -> None:
    stored = datetime(2026, 12, 6, 13, 44)
    leaderboards = leaderboards or {u: _leaderboard(u) for u in ("sp500", "sp400")}
    with db_session.get_session() as s:
        if "leaderboard" not in skip:
            for uni, payload in leaderboards.items():
                s.add(ApiCache(cache_key=f"leaderboard:{uni}", value_json=json.dumps(payload), fetched_at=stored))
        if "validation" not in skip:
            s.add(ApiCache(cache_key="universe_validation:sp500", fetched_at=stored,
                           value_json=json.dumps({"overall": {"mean_ic": 0.05, "t_stat": 2.05}})))
        for t in tickers:
            if "recommendations" not in skip:
                s.add(ApiCache(cache_key=f"reco:{t}", fetched_at=stored, value_json=json.dumps([
                    {"symbol": t, "period": "2026-11-01", "strongBuy": 8, "buy": 14, "hold": 8, "sell": 0, "strongSell": 0},
                    {"symbol": t, "period": "2026-10-01", "strongBuy": 8, "buy": 13, "hold": 8, "sell": 0, "strongSell": 0}])))
            if "profiles" not in skip:
                s.add(ApiCache(cache_key=f"profile:{t}", fetched_at=stored, value_json=json.dumps(
                    {"ticker": t, "name": f"{t} Inc", "sector": "Software", "country": "US",
                     "market_cap": 50746.98, "currency": "USD"})))
            if "fundamentals" not in skip:
                s.add(FundamentalsCache(ticker=t, fetched_at=stored, data_json=json.dumps(
                    {"metric": {"peTTM": 31.2, "52WeekHighDate": "2026-11-24", "roeTTM": None},
                     "metricType": "all", "symbol": t,
                     "series": {"annual": {"eps": [{"period": "2025-12-31", "v": 1.0}] * 400}}})))
    if "headlines" not in skip:
        _add_headlines(headlines, tickers[0])


def _add_headlines(n: int, ticker: str = "AAPL", *, start: int = 0) -> None:
    with db_session.get_session() as s:
        for i in range(start, start + n):
            s.add(NewsCache(ticker=ticker, headline=f"Headline {i}", source="Reuters",
                            url=f"https://example.test/story/{i}", sentiment_score=0.25,
                            published_at=datetime(2026, 12, 1) + timedelta(hours=i)))


def _take(store, *, now=NOW, commit="def5678"):
    with db_session.get_engine().connect() as conn:
        return snapshot.take_snapshot(conn, store, now=now, code_commit=commit)


def _table(store, path: str) -> list[dict]:
    return pq.read_table(io.BytesIO(store.read(path))).to_pylist()


# --------------------------------------------------------------------------
# What a snapshot holds.
# --------------------------------------------------------------------------

def test_one_dated_file_per_thing_and_a_manifest_that_counts_them(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)

    things = ("leaderboard", "members", "recommendations", "profiles", "headlines", "fundamentals", "validation")
    assert sorted(store.list_files()) == sorted([f"{t}/2026-12-06.parquet" for t in things] + ["runs/2026-12-06.json"])
    assert json.loads(store.read("runs/2026-12-06.json")) == manifest
    for t in things:
        entry = manifest["files"][f"{t}/2026-12-06.parquet"]
        data = store.read(f"{t}/2026-12-06.parquet")
        assert entry == {"rows": len(_table(store, f"{t}/2026-12-06.parquet")), "bytes": len(data),
                         "sha256": hashlib.sha256(data).hexdigest()}
    assert manifest["files"]["leaderboard/2026-12-06.parquet"]["rows"] == 900
    assert manifest["files"]["recommendations/2026-12-06.parquet"]["rows"] == 6      # 3 names x 2 months
    assert manifest["complete"] is True and manifest["skipped"] == []


def test_each_score_keeps_its_six_factor_scores_its_as_of_time_and_the_code_that_made_it(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)

    row = next(r for r in _table(store, "leaderboard/2026-12-06.parquet")
               if r["universe"] == "sp500" and r["rank"] == 1)
    assert {f"factor_{f}": row[f"factor_{f}"] for f in FACTORS} == {f"factor_{f}": 50.0 + j for j, f in enumerate(FACTORS)}
    assert (row["score"], row["recommendation"], row["generated_at"]) == (80.0, "Buy", "2026-12-06")
    assert (row["stored_at"], row["code_commit"]) == ("2026-12-06T13:44:00", "abc1234")
    assert manifest["leaderboards"]["sp500"] == {
        "generated_at": "2026-12-06", "stored_at": "2026-12-06T13:44:00", "code_commit": "abc1234",
        "rows": 500, "index_names": 500, "n_requested": 500, "n_withheld": 0, "n_no_sector": 0}
    assert (manifest["snapshot_date"], manifest["taken_at_utc"], manifest["snapshot_code_commit"]) == (
        "2026-12-06", "2026-12-06T15:30:05", "def5678")


def test_a_leaderboard_made_before_scores_were_stamped_says_the_commit_is_unknown(tmp_path):
    _seed(leaderboards={u: _leaderboard(u, code_commit=None) for u in ("sp500", "sp400")})
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)
    assert manifest["leaderboards"]["sp400"]["code_commit"] is None
    assert _table(store, "leaderboard/2026-12-06.parquet")[0]["code_commit"] is None


def test_todays_index_member_lists_are_saved_so_membership_has_a_dated_history(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)
    rows = _table(store, "members/2026-12-06.parquet")
    assert [r["ticker"] for r in rows if r["universe"] == "sp400"] == list(universe.tickers("sp400"))
    assert {r["universe"] for r in rows} == {"sp500", "sp400"} and len(rows) == 900
    assert manifest["members"] == {"sp500": 500, "sp400": 400}


def test_the_raw_numbers_keep_the_current_values_and_leave_the_history_block_out(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    _take(store)
    rows = _table(store, "fundamentals/2026-12-06.parquet")
    assert sorted(r["ticker"] for r in rows) == ["AAPL", "KO", "MSFT"]
    assert json.loads(rows[0]["metric_json"]) == {"peTTM": 31.2, "52WeekHighDate": "2026-11-24", "roeTTM": None}
    assert "series" not in rows[0]["metric_json"] and set(rows[0]) == {"ticker", "fetched_at", "metric_json"}


def test_headlines_keep_their_web_address_and_a_later_run_holds_only_the_new_ones(tmp_path):
    _seed(headlines=6)
    store = snapshot.FolderStore(tmp_path)
    first = _take(store)
    assert first["headlines"] == {"saved": True, "after_id": None, "max_id": 6, "days_since_last_saved": None,
                                  "rows_per_day": None, "compared_with": None,
                                  "note": "the first headlines file: nothing to compare with"}
    assert _table(store, "headlines/2026-12-06.parquet")[0] == {
        "id": 1, "ticker": "AAPL", "headline": "Headline 0", "source": "Reuters",
        "url": "https://example.test/story/0", "published_at": "2026-12-01T00:00:00", "sentiment_score": 0.25}

    _add_headlines(8, start=6)
    later = _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert [r["id"] for r in _table(store, "headlines/2026-12-09.parquet")] == list(range(7, 15))
    assert later["headlines"] == {"saved": True, "after_id": 6, "max_id": 14, "days_since_last_saved": 3,
                                  "rows_per_day": 8 / 3, "compared_with": None,
                                  "note": "no earlier headlines file from a Wednesday run to compare with"}
    assert later["previous_run"] == "2026-12-06"


# --------------------------------------------------------------------------
# It only reads the database, and never overwrites the store.
# --------------------------------------------------------------------------

def test_the_job_only_reads_the_database(tmp_path):
    _seed()
    seen = []
    engine = db_session.get_engine()
    listener = lambda conn, cursor, statement, *rest: seen.append(statement.strip().split()[0].lower())  # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        _take(snapshot.FolderStore(tmp_path))
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    assert seen and set(seen) == {"select"}


def test_a_second_run_on_the_same_date_changes_nothing(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    first = _take(store)
    before = {p: store.read(p) for p in store.list_files()}
    _add_headlines(5, start=6)

    again = _take(store, now=datetime(2026, 12, 6, 21, 0))
    assert again["already_done"] is True and again["files"] == first["files"]
    assert {p: store.read(p) for p in store.list_files()} == before


def test_a_folder_store_refuses_to_overwrite_a_file(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    store.write_new({"runs/2026-12-06.json": b"one"}, "first")
    with pytest.raises(snapshot.SnapshotError, match="already exists"):
        store.write_new({"other/x.parquet": b"new", "runs/2026-12-06.json": b"two"}, "second")
    assert store.read("runs/2026-12-06.json") == b"one" and store.list_files() == ["runs/2026-12-06.json"]


# --------------------------------------------------------------------------
# It fails loudly, and saves what passed. A file that fails a check is not
# written and the run is not complete, but the files that passed are kept: one
# empty pull must not cost that week's leaderboards. The manifest says what was
# skipped and why.
# --------------------------------------------------------------------------

def _others(missing: str) -> list[str]:
    things = ("leaderboard", "members", "recommendations", "profiles", "headlines", "fundamentals", "validation")
    return sorted(f"{t}/2026-12-06.parquet" for t in things if t != missing)


@pytest.mark.parametrize("missing", ["recommendations", "profiles", "headlines", "fundamentals", "validation"])
def test_an_empty_file_is_skipped_with_its_reason_and_the_rest_is_saved(tmp_path, missing):
    _seed(skip=(missing,))
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)

    assert manifest["complete"] is False
    assert manifest["skipped"] == [{"file": f"{missing}/2026-12-06.parquet", "reason": "0 rows"}]
    assert sorted(manifest["files"]) == _others(missing)
    assert sorted(store.list_files()) == sorted(_others(missing) + ["runs/2026-12-06.json"])
    assert json.loads(store.read("runs/2026-12-06.json")) == manifest      # the manifest records the skip


def test_no_leaderboard_at_all_is_skipped_for_each_index_and_the_rest_is_saved(tmp_path):
    _seed(skip=("leaderboard",))
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)
    assert sorted(manifest["skipped"], key=lambda e: e["part"]) == [
        {"file": "leaderboard/2026-12-06.parquet", "part": "sp400", "reason": "no leaderboard in the database"},
        {"file": "leaderboard/2026-12-06.parquet", "part": "sp500", "reason": "no leaderboard in the database"}]
    assert sorted(manifest["files"]) == _others("leaderboard") and manifest["leaderboards"] == {}


def test_a_leaderboard_under_ninety_percent_of_its_index_is_left_out_and_the_other_index_is_saved(tmp_path):
    thin = list(universe.tickers("sp500"))[:449]                 # 449 of 500 is 89.8%
    _seed(leaderboards={"sp500": _leaderboard("sp500", names=thin), "sp400": _leaderboard("sp400")})
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)

    assert manifest["complete"] is False
    assert manifest["skipped"] == [{"file": "leaderboard/2026-12-06.parquet", "part": "sp500",
                                    "reason": "449 of 500 names (89.8%), under 90%"}]
    rows = _table(store, "leaderboard/2026-12-06.parquet")
    assert {r["universe"] for r in rows} == {"sp400"} and len(rows) == 400
    assert list(manifest["leaderboards"]) == ["sp400"]


def test_a_missing_leaderboard_is_reported_and_the_one_that_is_there_is_saved(tmp_path):
    _seed(leaderboards={"sp500": _leaderboard("sp500")})
    store = snapshot.FolderStore(tmp_path)
    manifest = _take(store)
    assert manifest["skipped"] == [{"file": "leaderboard/2026-12-06.parquet", "part": "sp400",
                                    "reason": "no leaderboard in the database"}]
    assert manifest["files"]["leaderboard/2026-12-06.parquet"]["rows"] == 500


def _drop_profiles(*tickers):
    with db_session.get_session() as s:
        for t in tickers:
            s.delete(s.get(ApiCache, f"profile:{t}"))


def test_a_row_count_under_half_is_compared_with_the_last_saved_file_of_that_kind(tmp_path):
    _seed(tickers=("AAPL", "MSFT", "KO", "PEP", "JNJ"))
    store = snapshot.FolderStore(tmp_path)
    _take(store)
    _drop_profiles("KO", "PEP", "JNJ")                           # three of five profiles vanish: 40% of last time
    _add_headlines(8, start=6)

    second = _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert second["skipped"] == [{"file": "profiles/2026-12-09.parquet",
                                  "reason": "2 rows, under half of the last saved file's 5 (2026-12-06)"}]
    assert "profiles/2026-12-09.parquet" not in store.list_files()
    assert "recommendations/2026-12-09.parquet" in store.list_files()

    # The next run is still measured against 6 Dec, the last profiles file that was SAVED,
    # not against the run that was skipped.
    _add_headlines(8, start=14)
    third = _take(store, now=datetime(2026, 12, 13, 15, 30))
    assert third["skipped"] == [{"file": "profiles/2026-12-13.parquet",
                                 "reason": "2 rows, under half of the last saved file's 5 (2026-12-06)"}]


def test_a_real_drop_can_be_accepted_for_one_run_by_naming_the_thing(tmp_path):
    _seed(tickers=("AAPL", "MSFT", "KO", "PEP", "JNJ"))
    store = snapshot.FolderStore(tmp_path)
    _take(store)
    _drop_profiles("KO", "PEP", "JNJ")
    _add_headlines(8, start=6)
    with db_session.get_engine().connect() as conn:
        manifest = snapshot.take_snapshot(conn, store, now=datetime(2026, 12, 9, 15, 30), code_commit="x",
                                          allow_smaller={"profiles"})
    assert manifest["complete"] is True and manifest["files"]["profiles/2026-12-09.parquet"]["rows"] == 2
    assert manifest["smaller_counts_accepted_for"] == ["profiles"]


def test_headlines_are_counted_per_day_because_the_first_file_holds_the_whole_table(tmp_path):
    _seed(headlines=600)
    store = snapshot.FolderStore(tmp_path)
    _take(store)
    _add_headlines(90, start=600)                               # 30 a day over 3 days: far under 600, and fine
    second = _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert second["headlines"]["rows_per_day"] == 30 and second["complete"] is True and second["flagged"] == []


# Headlines arrive in a weekly burst (measured 10 Dec 2026): the two weekend
# screens add ~26,000, the nightly warm-up ~1,000 a night. The Sunday run
# catches the burst and the Wednesday run never does, so each run is compared
# with the last one on its OWN weekday. A headlines file is always saved: a
# refused one is lost once the nightly prune deletes its rows.
SUN6, WED9, SUN13, WED16, SUN20 = (datetime(2026, 12, d, 15, 30) for d in (6, 9, 13, 16, 20))


def _week_of_runs(store, *, sunday_20: int) -> dict:
    """Snapshots on 6, 9, 13, 16 and 20 Dec: 100 headlines a day in a Sunday run's
    window, 10 a day in a Wednesday's, and `sunday_20` headlines for 20 Dec."""
    _seed(headlines=600)
    runs = {"sun6": _take(store, now=SUN6)}
    start = 600
    for name, when, n in (("wed9", WED9, 30), ("sun13", SUN13, 400), ("wed16", WED16, 30), ("sun20", SUN20, sunday_20)):
        _add_headlines(n, start=start)
        start += n
        runs[name] = _take(store, now=when)
    return runs


def test_a_normal_wednesday_is_compared_with_the_last_wednesday_and_does_not_go_red(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    runs = _week_of_runs(store, sunday_20=400)
    wed16 = runs["wed16"]
    # 10 a day: a tenth of the Sunday before it, which the old check refused. Against the last Wednesday it is level.
    assert wed16["headlines"]["rows_per_day"] == 10
    assert wed16["headlines"]["compared_with"] == {"snapshot_date": "2026-12-09", "rows_per_day": 10}
    assert wed16["flagged"] == [] and wed16["skipped"] == [] and wed16["complete"] is True
    assert "headlines/2026-12-16.parquet" in store.list_files()


def test_the_first_run_on_a_weekday_is_saved_and_says_there_was_nothing_to_compare_with(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    runs = _week_of_runs(store, sunday_20=400)
    assert runs["wed9"]["headlines"]["note"] == "no earlier headlines file from a Wednesday run to compare with"
    # The 6 Dec file was the first: it holds the whole table and has no rate, so 13 Dec has no Sunday to go by.
    assert runs["sun13"]["headlines"]["note"] == "no earlier headlines file from a Sunday run to compare with"
    for name in ("wed9", "sun13"):
        assert runs[name]["headlines"]["saved"] is True and runs[name]["headlines"]["compared_with"] is None
        assert runs[name]["flagged"] == [] and runs[name]["complete"] is True


def test_a_hand_run_on_another_weekday_is_saved_without_going_red(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    _week_of_runs(store, sunday_20=400)
    _add_headlines(5, start=1460)                                # a quiet Friday: 1 a day since 20 Dec
    friday = _take(store, now=datetime(2026, 12, 25, 13, 0))
    assert friday["headlines"]["saved"] is True and friday["headlines"]["rows_per_day"] == 1
    assert friday["headlines"]["note"] == "no earlier headlines file from a Friday run to compare with"
    assert friday["flagged"] == [] and friday["complete"] is True


def test_a_broken_sunday_still_goes_red_but_its_headlines_are_saved(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    runs = _week_of_runs(store, sunday_20=40)                    # 10 a day on a Sunday: the screens' news is missing
    sun20 = runs["sun20"]
    assert sun20["flagged"] == [{"file": "headlines/2026-12-20.parquet",
                                 "reason": "10.0 rows a day, under half of the last Sunday file's 100.0 "
                                           "(2026-12-13). The file was saved."}]
    assert sun20["headlines"]["compared_with"] == {"snapshot_date": "2026-12-13", "rows_per_day": 100}
    assert sun20["skipped"] == [] and sun20["complete"] is True
    ids = [r["id"] for r in _table(store, "headlines/2026-12-20.parquet")]
    assert (ids[0], ids[-1], len(ids)) == (1061, 1100, 40)
    assert sun20["headlines"]["max_id"] == 1100                  # the next run starts after what was saved


def test_a_low_count_can_be_accepted_for_one_run_and_the_run_is_not_red(tmp_path):
    store = snapshot.FolderStore(tmp_path)
    _week_of_runs(store, sunday_20=400)
    _add_headlines(40, start=1460)
    with db_session.get_engine().connect() as conn:
        manifest = snapshot.take_snapshot(conn, store, now=datetime(2026, 12, 27, 15, 30), code_commit="x",
                                          allow_smaller={"headlines"})
    assert manifest["flagged"] == [] and manifest["headlines"]["saved"] is True
    assert manifest["headlines"]["note"] == "a smaller count was accepted for this run"
    assert manifest["smaller_counts_accepted_for"] == ["headlines"]


def test_the_headlines_watermark_only_moves_when_a_headlines_file_is_saved(tmp_path):
    _seed(headlines=6)
    store = snapshot.FolderStore(tmp_path)
    assert _take(store)["headlines"]["max_id"] == 6

    # 9 Dec: no new headline at all. The headlines file is skipped; everything else is saved.
    second = _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert second["skipped"] == [{"file": "headlines/2026-12-09.parquet", "reason": "0 rows"}]
    assert second["headlines"] == {"saved": False, "after_id": 6, "max_id": None, "days_since_last_saved": 3,
                                   "rows_per_day": None, "compared_with": None, "note": None}
    assert "headlines/2026-12-09.parquet" not in store.list_files()

    # 13 Dec: eight have arrived. The run starts after id 6, the last id that was SAVED, so none is lost,
    # and its rate is measured over the 7 days since that file.
    _add_headlines(8, start=6)
    third = _take(store, now=datetime(2026, 12, 13, 15, 30))
    assert [r["id"] for r in _table(store, "headlines/2026-12-13.parquet")] == list(range(7, 15))
    assert third["headlines"] == {"saved": True, "after_id": 6, "max_id": 14, "days_since_last_saved": 7,
                                  "rows_per_day": 8 / 7, "compared_with": None,
                                  "note": "no earlier headlines file from a Sunday run to compare with"}
    assert third["complete"] is True and third["previous_run"] == "2026-12-09"


class _LossyStore(snapshot.FolderStore):
    """A store that keeps a damaged copy of one file, as a cut-off upload would."""

    def write_new(self, files, message):
        files = {p: (d[:-20] if p.startswith("profiles/") else d) for p, d in files.items()}
        super().write_new(files, message)


def test_what_was_written_is_read_back_before_success_is_reported(tmp_path):
    _seed()
    store = _LossyStore(tmp_path)
    with pytest.raises(snapshot.SnapshotError, match="profiles/2026-12-06.parquet: read back differs"):
        _take(store)
    assert "runs/2026-12-06.json" not in store.list_files()      # no manifest: the run is not complete


def test_a_run_that_stopped_half_way_is_finished_without_overwriting(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    with pytest.raises(snapshot.SnapshotError):
        _take(_LossyStore(tmp_path))                             # leaves every file, one of them damaged
    damaged = store.read("profiles/2026-12-06.parquet")

    with pytest.raises(snapshot.SnapshotError, match="profiles/2026-12-06.parquet: already there and cannot be read"):
        _take(store)
    assert store.read("profiles/2026-12-06.parquet") == damaged  # still not overwritten: a person must look


# --------------------------------------------------------------------------
# The Hugging Face store. The fake checks every call against the installed
# library's own signature, so a keyword the real client does not take fails here.
# Not measured against the real service: that is the first manual run.
# --------------------------------------------------------------------------

class _FakeHub:
    def __init__(self, folder):
        self.folder, self.files, self.commits = folder, {}, []

    def _check(self, name, *args, **kwargs):
        from huggingface_hub import HfApi
        inspect.signature(getattr(HfApi, name)).bind(self, *args, **kwargs)

    def list_repo_files(self, repo_id, **kwargs):
        self._check("list_repo_files", repo_id, **kwargs)
        assert kwargs["repo_type"] == "dataset"
        return sorted(self.files)

    def create_commit(self, repo_id, operations, **kwargs):
        self._check("create_commit", repo_id, operations, **kwargs)
        assert kwargs["repo_type"] == "dataset"
        operations = list(operations)
        self.commits.append((repo_id, kwargs["commit_message"], [op.path_in_repo for op in operations]))
        for op in operations:
            self.files[op.path_in_repo] = op.path_or_fileobj

    def hf_hub_download(self, repo_id, filename, **kwargs):
        self._check("hf_hub_download", repo_id, filename, **kwargs)
        assert kwargs["repo_type"] == "dataset" and kwargs["force_download"] is True
        path = self.folder / filename.replace("/", "__")
        path.write_bytes(self.files[filename])
        return str(path)


def test_the_hub_store_writes_one_commit_to_the_one_dataset_and_reads_it_back_fresh(tmp_path):
    hub = _FakeHub(tmp_path)
    store = snapshot.HubStore("someone/snapshots", token="hf_test", api=hub)
    store.write_new({"profiles/2026-12-06.parquet": b"abc", "members/2026-12-06.parquet": b"def"}, "snapshot 2026-12-06")

    assert hub.commits == [("someone/snapshots", "snapshot 2026-12-06",
                            ["profiles/2026-12-06.parquet", "members/2026-12-06.parquet"])]
    assert store.list_files() == ["members/2026-12-06.parquet", "profiles/2026-12-06.parquet"]
    assert store.read("profiles/2026-12-06.parquet") == b"abc"
    with pytest.raises(snapshot.SnapshotError, match="already exists"):
        store.write_new({"profiles/2026-12-06.parquet": b"xyz"}, "again")
    assert len(hub.commits) == 1


def test_a_whole_snapshot_goes_through_the_hub_store(tmp_path):
    _seed()
    hub = _FakeHub(tmp_path)
    manifest = _take(snapshot.HubStore("someone/snapshots", token="hf_test", api=hub))
    assert [message for _, message, _ in hub.commits] == ["snapshot 2026-12-06: data", "snapshot 2026-12-06: manifest"]
    assert json.loads(hub.files["runs/2026-12-06.json"]) == manifest


# --------------------------------------------------------------------------
# The read-only connection, and the bar shared with the bots.
# --------------------------------------------------------------------------

def test_the_read_only_connection_reads_and_is_closed_afterwards():
    _seed()
    with snapshot.read_only(db_session.get_engine()) as conn:
        assert len(snapshot._profiles(conn)[0]) == 3
    assert conn.closed


def test_the_startup_check_passes_only_for_the_least_privilege_role_in_a_read_only_transaction():
    check = snapshot.require_least_privilege
    check("copilot_app", bypasses_row_security=False, read_only="on", expected_role="copilot_app")   # no error
    with pytest.raises(snapshot.SnapshotError, match="connected as postgres, not as copilot_app"):
        check("postgres", bypasses_row_security=True, read_only="on", expected_role="copilot_app")
    with pytest.raises(snapshot.SnapshotError, match="copilot_app can bypass row-level security"):
        check("copilot_app", bypasses_row_security=True, read_only="on", expected_role="copilot_app")
    with pytest.raises(snapshot.SnapshotError, match="the transaction is not read-only"):
        check("copilot_app", bypasses_row_security=False, read_only="off", expected_role="copilot_app")


def test_the_expected_role_is_the_one_the_setup_script_makes(monkeypatch):
    monkeypatch.delenv("APP_DB_ROLE", raising=False)
    assert snapshot.expected_role() == _script("setup_app_role").ROLE == "copilot_app"
    monkeypatch.setenv("APP_DB_ROLE", "another_role")
    assert snapshot.expected_role() == "another_role"


def test_the_leaderboard_bar_is_the_bots_own():
    from engine.bot.strategies import screener_common
    assert snapshot.MIN_LEADERBOARD_COVERAGE == screener_common.MIN_MERGE_COVERAGE


# --------------------------------------------------------------------------
# The job script.
# --------------------------------------------------------------------------

import importlib.util  # noqa: E402
import pathlib  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_mod", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def job(monkeypatch):
    module = _script("snapshot_data")
    monkeypatch.setattr(module, "configure", lambda: None)      # the test database is already set up
    monkeypatch.setattr(module, "utcnow", lambda: NOW)
    for name in ("SNAPSHOT_FOLDER", "SNAPSHOT_DATASET", "HF_SNAPSHOT_TOKEN", "GITHUB_SHA", "SNAPSHOT_ALLOW_SMALLER"):
        monkeypatch.delenv(name, raising=False)
    return module


def test_the_job_prints_what_it_wrote_and_exits_zero(job, tmp_path, monkeypatch, capsys):
    _seed()
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    monkeypatch.setenv("GITHUB_SHA", "0123abc")
    assert job.main() == 0
    out = capsys.readouterr().out
    assert "leaderboard/2026-12-06.parquet" in out and "900 rows" in out and "read back and matched" in out
    assert json.loads((tmp_path / "runs" / "2026-12-06.json").read_text())["snapshot_code_commit"] == "0123abc"


def test_the_job_goes_red_and_says_what_was_skipped_but_keeps_what_passed(job, tmp_path, monkeypatch, capsys):
    _seed(skip=("profiles",))
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    assert job.main() == 1
    out = capsys.readouterr().out
    assert "SNAPSHOT FAILED: 1 of 7 files was not saved" in out
    assert "NOT SAVED profiles/2026-12-06.parquet: 0 rows" in out
    assert (tmp_path / "leaderboard" / "2026-12-06.parquet").is_file()
    assert json.loads((tmp_path / "runs" / "2026-12-06.json").read_text())["complete"] is False


def test_a_second_run_on_a_day_that_was_not_complete_stays_red(job, tmp_path, monkeypatch, capsys):
    _seed(skip=("profiles",))
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    assert job.main() == 1 and job.main() == 1
    out = capsys.readouterr().out
    assert "already taken" in out and out.count("NOT SAVED profiles/2026-12-06.parquet: 0 rows") == 2


def _job_runs(job, monkeypatch, tmp_path, *, sunday_20: int) -> list[int]:
    """The job run on 6, 9, 13, 16 and 20 Dec, as in _week_of_runs. Returns the exit codes."""
    _seed(headlines=600)
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    codes, start = [job.main()], 600
    for when, n in ((WED9, 30), (SUN13, 400), (WED16, 30), (SUN20, sunday_20)):
        _add_headlines(n, start=start)
        start += n
        monkeypatch.setattr(job, "utcnow", lambda when=when: when)
        codes.append(job.main())
    return codes


def test_the_job_goes_red_for_a_broken_sunday_and_says_the_headlines_were_saved(job, tmp_path, monkeypatch, capsys):
    assert _job_runs(job, monkeypatch, tmp_path, sunday_20=40) == [0, 0, 0, 0, 1]
    out = capsys.readouterr().out.split("snapshot 2026-12-20")[1]
    assert ("CHECK FAILED headlines/2026-12-20.parquet: 10.0 rows a day, under half of the last Sunday file's "
            "100.0 (2026-12-13). The file was saved.") in out
    assert "7 files written, read back and matched" in out
    assert "SNAPSHOT FAILED: every file was saved, but 1 failed its check" in out
    assert job.main() == 1                                       # a second run that day stays red
    assert "CHECK FAILED headlines/2026-12-20.parquet" in capsys.readouterr().out


def test_the_job_stays_green_on_a_normal_wednesday_and_prints_what_it_compared(job, tmp_path, monkeypatch, capsys):
    assert _job_runs(job, monkeypatch, tmp_path, sunday_20=400) == [0, 0, 0, 0, 0]
    out = capsys.readouterr().out
    assert "headlines: no earlier headlines file from a Wednesday run to compare with" in out.split(
        "snapshot 2026-12-09")[1].split("snapshot 2026-12-13")[0]
    assert "headlines: 10.0 a day, against 10.0 in the last Wednesday file (2026-12-09)" in out.split(
        "snapshot 2026-12-16")[1].split("snapshot 2026-12-20")[0]
    assert "SNAPSHOT FAILED" not in out


def test_the_job_passes_on_the_things_whose_smaller_count_is_accepted(job, tmp_path, monkeypatch):
    _seed(tickers=("AAPL", "MSFT", "KO", "PEP", "JNJ"))
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    assert job.main() == 0
    _drop_profiles("KO", "PEP", "JNJ")
    _add_headlines(8, start=6)
    monkeypatch.setattr(job, "utcnow", lambda: datetime(2026, 12, 9, 15, 30))
    monkeypatch.setenv("SNAPSHOT_ALLOW_SMALLER", "profiles, validation")
    assert job.main() == 0
    assert json.loads((tmp_path / "runs" / "2026-12-09.json").read_text())["smaller_counts_accepted_for"] == [
        "profiles", "validation"]


def test_a_second_run_the_same_day_says_so_and_exits_zero(job, tmp_path, monkeypatch, capsys):
    _seed()
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    assert job.main() == 0 and job.main() == 0
    assert "already taken" in capsys.readouterr().out


def test_the_job_refuses_to_run_without_somewhere_to_write(job, capsys):
    assert job.main() == 2
    assert "SNAPSHOT_DATASET" in capsys.readouterr().out


def test_the_job_uses_the_dataset_and_its_own_token_when_given(job, monkeypatch):
    monkeypatch.setenv("SNAPSHOT_DATASET", "someone/snapshots")
    monkeypatch.setenv("HF_SNAPSHOT_TOKEN", "hf_only_this_dataset")
    store = job.store_from_environment()
    assert isinstance(store, snapshot.HubStore)
    assert (store.repo_id, store.token) == ("someone/snapshots", "hf_only_this_dataset")


# --------------------------------------------------------------------------
# The monthly second copy (scripts/mirror_snapshots.py).
# --------------------------------------------------------------------------

def _two_runs(tmp_path) -> snapshot.FolderStore:
    _seed()
    source = snapshot.FolderStore(tmp_path / "dataset")
    _take(source)
    _add_headlines(8, start=6)
    _take(source, now=datetime(2026, 12, 9, 15, 30))
    return source


def test_the_second_copy_holds_every_file_and_is_checked_against_the_manifests(tmp_path):
    mirror = _script("mirror_snapshots")
    source = _two_runs(tmp_path)
    copy = snapshot.FolderStore(tmp_path / "copy")

    report = mirror.mirror(source, copy)
    assert copy.list_files() == source.list_files() and len(copy.list_files()) == 16
    assert all(copy.read(p) == source.read(p) for p in source.list_files())
    assert report == {"runs": 2, "files_in_the_manifests": 14, "copied": 16, "already_there": 0}


def test_the_second_copy_only_adds_what_is_new_and_never_overwrites(tmp_path):
    mirror = _script("mirror_snapshots")
    source = snapshot.FolderStore(tmp_path / "dataset")
    copy = snapshot.FolderStore(tmp_path / "copy")
    _seed()
    _take(source)
    mirror.mirror(source, copy)
    _add_headlines(8, start=6)
    _take(source, now=datetime(2026, 12, 9, 15, 30))

    report = mirror.mirror(source, copy)
    assert (report["copied"], report["already_there"]) == (8, 8)
    assert copy.list_files() == source.list_files()


def test_the_second_copy_fails_when_a_file_does_not_match_its_manifest(tmp_path):
    mirror = _script("mirror_snapshots")
    source = _two_runs(tmp_path)
    copy = snapshot.FolderStore(tmp_path / "copy")
    mirror.mirror(source, copy)
    (tmp_path / "copy" / "profiles" / "2026-12-06.parquet").write_bytes(b"damaged")

    with pytest.raises(snapshot.SnapshotError, match="profiles/2026-12-06.parquet: the copy does not match its manifest"):
        mirror.mirror(source, copy)


def test_the_second_copy_fails_when_the_dataset_has_lost_a_file(tmp_path):
    mirror = _script("mirror_snapshots")
    source = _two_runs(tmp_path)
    (tmp_path / "dataset" / "members" / "2026-12-09.parquet").unlink()
    with pytest.raises(snapshot.SnapshotError, match="members/2026-12-09.parquet: in a manifest but not in the dataset"):
        mirror.mirror(source, snapshot.FolderStore(tmp_path / "copy"))


# --------------------------------------------------------------------------
# Found in code review, 3 Dec 2026.
# --------------------------------------------------------------------------

class _FailsOneReadBack(snapshot.FolderStore):
    """A store whose first read of one file fails, as a dropped connection would.
    The file itself is stored whole."""

    def __init__(self, root, path):
        super().__init__(root)
        self.path, self.failed = path, False

    def read(self, path):
        if path == self.path and not self.failed:
            self.failed = True
            return b"not what was written"
        return super().read(path)


def test_a_finished_retry_does_not_skip_headlines_that_arrived_in_between(tmp_path):
    _seed(headlines=6)
    with pytest.raises(snapshot.SnapshotError, match="read back differs"):
        _take(_FailsOneReadBack(tmp_path, "profiles/2026-12-06.parquet"))       # every file is stored; no manifest
    _add_headlines(4, start=6)                                                   # ids 7 to 10 arrive before the retry

    store = snapshot.FolderStore(tmp_path)
    retry = _take(store, now=datetime(2026, 12, 6, 17, 0))
    assert sorted(retry["kept_from_a_run_that_did_not_finish"]) == sorted(retry["files"])    # all seven were kept
    assert [r["id"] for r in _table(store, "headlines/2026-12-06.parquet")] == [1, 2, 3, 4, 5, 6]
    assert retry["headlines"]["max_id"] == 6                                     # what the kept file holds, not 10

    _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert [r["id"] for r in _table(store, "headlines/2026-12-09.parquet")] == [7, 8, 9, 10]


def test_a_column_that_only_some_rows_have_is_kept():
    data = snapshot.to_parquet([{"a": 1}, {"a": 2, "b": 3.5}])
    assert pq.read_table(io.BytesIO(data)).to_pylist() == [{"a": 1, "b": None}, {"a": 2, "b": 3.5}]


def test_a_factor_only_one_index_has_is_not_dropped_from_the_leaderboard_file(tmp_path):
    newer = _leaderboard("sp500")
    for row in newer["rows"]:
        row["factor_scores"]["quality"] = 61.0
    _seed(leaderboards={"sp400": _leaderboard("sp400"), "sp500": newer})
    store = snapshot.FolderStore(tmp_path)
    _take(store)
    rows = _table(store, "leaderboard/2026-12-06.parquet")
    assert {r["factor_quality"] for r in rows if r["universe"] == "sp500"} == {61.0}
    assert {r["factor_quality"] for r in rows if r["universe"] == "sp400"} == {None}


def test_the_manifest_counts_names_read_against_names_written(tmp_path):
    _seed(tickers=("AAPL", "MSFT", "KO", "PEP"))
    with db_session.get_session() as s:
        s.get(FundamentalsCache, "KO").data_json = json.dumps({"error": "API limit reached"})   # no current values
        s.get(ApiCache, "reco:PEP").value_json = "[]"                                            # no months at all
        s.get(ApiCache, "profile:MSFT").value_json = "null"
    manifest = _take(snapshot.FolderStore(tmp_path))
    assert manifest["coverage"] == {
        "fundamentals": {"names_read": 4, "names_written": 3, "left_out": ["KO"]},
        "recommendations": {"names_read": 4, "names_written": 3, "left_out": ["PEP"]},
        "profiles": {"names_read": 4, "names_written": 3, "left_out": ["MSFT"]}}


def test_a_thing_the_last_run_did_not_have_is_not_compared(tmp_path):
    _seed()
    store = snapshot.FolderStore(tmp_path)
    first = _take(store)
    older = {**first, "files": {p: e for p, e in first["files"].items() if not p.startswith("validation/")}}
    (tmp_path / "runs" / "2026-12-06.json").write_text(json.dumps(older), encoding="utf-8")
    (tmp_path / "validation" / "2026-12-06.parquet").unlink()
    _add_headlines(8, start=6)
    later = _take(store, now=datetime(2026, 12, 9, 15, 30))
    assert later["files"]["validation/2026-12-09.parquet"]["rows"] == 1


def test_a_file_in_runs_that_is_not_a_dated_manifest_fails_with_its_name(tmp_path):
    _seed()
    (tmp_path / "runs").mkdir()
    (tmp_path / "runs" / "notes.json").write_text("{}", encoding="utf-8")
    with pytest.raises(snapshot.SnapshotError, match="runs/notes.json: not a dated run manifest"):
        _take(snapshot.FolderStore(tmp_path))


def test_any_other_failure_also_gets_one_plain_line_and_a_non_zero_exit(job, tmp_path, monkeypatch, capsys):
    _seed()
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))

    def refuse(*args, **kwargs):
        raise ConnectionError("the store refused the connection")
    monkeypatch.setattr(snapshot.FolderStore, "list_files", refuse)
    assert job.main() == 1
    assert "SNAPSHOT FAILED: ConnectionError: the store refused the connection" in capsys.readouterr().out


def test_the_job_says_which_names_were_left_out(job, tmp_path, monkeypatch, capsys):
    _seed(tickers=("AAPL", "MSFT", "KO", "PEP"))
    with db_session.get_session() as s:
        s.get(FundamentalsCache, "KO").data_json = json.dumps({"error": "API limit reached"})
    monkeypatch.setenv("SNAPSHOT_FOLDER", str(tmp_path))
    assert job.main() == 0
    assert "fundamentals: 3 of 4 names written; left out: KO" in capsys.readouterr().out


def test_the_second_copy_fails_when_the_dataset_has_lost_a_whole_run(tmp_path):
    mirror = _script("mirror_snapshots")
    source = _two_runs(tmp_path)
    copy = snapshot.FolderStore(tmp_path / "copy")
    mirror.mirror(source, copy)
    for path in [p for p in source.list_files() if "2026-12-06" in p]:
        (tmp_path / "dataset" / path).unlink()

    with pytest.raises(snapshot.SnapshotError, match="runs/2026-12-06.json: in the copy but no longer in the dataset"):
        mirror.mirror(source, copy)


# --------------------------------------------------------------------------
# The PC's own read-only token, and the log the scheduled copy writes
# (the owner, 3 Dec 2026).
# --------------------------------------------------------------------------

STAMP = "2027-01-01 10:00:07 +1300"


@pytest.fixture
def copy_script(monkeypatch):
    module = _script("mirror_snapshots")
    monkeypatch.setattr(module, "now_text", lambda: STAMP)
    for name in ("SNAPSHOT_DATASET", "HF_SNAPSHOT_TOKEN", "HF_SNAPSHOT_READ_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    return module


def test_the_second_copy_reads_with_the_read_only_token_not_the_write_token(copy_script, monkeypatch):
    monkeypatch.setenv("SNAPSHOT_DATASET", "someone/snapshots")
    monkeypatch.setenv("HF_SNAPSHOT_READ_TOKEN", "hf_can_only_read")
    monkeypatch.setenv("HF_SNAPSHOT_TOKEN", "hf_can_write")
    store = copy_script.source_from_environment(None)
    assert isinstance(store, snapshot.HubStore)
    assert (store.repo_id, store.token) == ("someone/snapshots", "hf_can_only_read")


def test_the_second_copy_will_not_run_on_the_write_token(copy_script, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SNAPSHOT_DATASET", "someone/snapshots")
    monkeypatch.setenv("HF_SNAPSHOT_TOKEN", "hf_can_write")
    assert copy_script.main(["--to", str(tmp_path / "copy")]) == 2
    assert "HF_SNAPSHOT_READ_TOKEN" in capsys.readouterr().out
    assert not (tmp_path / "copy").exists()


def test_the_scheduled_copy_adds_one_dated_line_to_its_log_each_run(copy_script, tmp_path):
    _two_runs(tmp_path)
    log = tmp_path / "logs" / "copy-log.txt"
    args = ["--from-folder", str(tmp_path / "dataset"), "--to", str(tmp_path / "copy"), "--log", str(log)]

    assert copy_script.main(args) == 0
    assert copy_script.main(args) == 0
    lines = log.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2                      # the second run adds a line; it does not replace the first
    assert lines[0] == (f"{STAMP}  OK  2 runs, 14 data files. Copied 16, already there and checked 0. "
                        f"Copy: {tmp_path / 'copy'}")
    assert lines[1].startswith(f"{STAMP}  OK  ") and "Copied 0, already there and checked 16" in lines[1]


def test_a_failed_copy_is_written_to_the_log_and_the_run_still_fails(copy_script, tmp_path):
    _two_runs(tmp_path)
    log = tmp_path / "copy-log.txt"
    args = ["--from-folder", str(tmp_path / "dataset"), "--to", str(tmp_path / "copy"), "--log", str(log)]
    assert copy_script.main(args) == 0
    (tmp_path / "copy" / "profiles" / "2026-12-06.parquet").write_bytes(b"damaged")

    assert copy_script.main(args) == 1
    assert log.read_text(encoding="utf-8").splitlines()[-1] == (
        f"{STAMP}  FAILED  SECOND COPY FAILED: profiles/2026-12-06.parquet: the copy does not match its manifest")


def test_a_copy_with_no_token_is_written_to_the_log_too(copy_script, tmp_path, monkeypatch):
    monkeypatch.setenv("SNAPSHOT_DATASET", "someone/snapshots")
    log = tmp_path / "copy-log.txt"
    assert copy_script.main(["--to", str(tmp_path / "copy"), "--log", str(log)]) == 2
    line = log.read_text(encoding="utf-8").splitlines()[-1]
    assert line.startswith(f"{STAMP}  FAILED  Nowhere to read from") and "HF_SNAPSHOT_READ_TOKEN" in line


def test_a_fault_nobody_planned_for_is_written_to_the_log_before_it_stops_the_run(copy_script, tmp_path, monkeypatch):
    _two_runs(tmp_path)
    log = tmp_path / "copy-log.txt"

    def dropped(source, copy):
        raise ConnectionError("the connection dropped")

    monkeypatch.setattr(copy_script, "mirror", dropped)
    with pytest.raises(ConnectionError):
        copy_script.main(["--from-folder", str(tmp_path / "dataset"), "--to", str(tmp_path / "copy"), "--log", str(log)])
    assert log.read_text(encoding="utf-8").splitlines() == [f"{STAMP}  FAILED  ConnectionError: the connection dropped"]


def test_without_a_log_file_the_copy_writes_none(copy_script, tmp_path):
    _two_runs(tmp_path)
    assert copy_script.main(["--from-folder", str(tmp_path / "dataset"), "--to", str(tmp_path / "copy")]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["copy", "dataset"]
