"""
Snapshot job: copy what the platform overwrites or deletes to dated files that
are never overwritten (GitHub Actions, see .github/workflows/snapshot-data.yml).

Twice a week it saves both leaderboards with each name's six factor scores,
the index member lists, analyst recommendations, company profiles, the
headlines added since the last run, the current values the live score read,
and the stored validation results. What, why and the rules it keeps are in
engine/snapshot.py.

It only READS the database: it connects as the least-privilege `copilot_app`
role, in a transaction the database itself has made read-only. It writes only
to the snapshot store.

Where it writes, from the environment:
    SNAPSHOT_DATASET + HF_SNAPSHOT_TOKEN   a private Hugging Face dataset, and a
                                           fine-grained token that can write to
                                           that one dataset and nothing else
    SNAPSHOT_FOLDER                        a folder on this machine instead
                                           (a copy by hand, or a trial run)

A file that fails a check (empty, a leaderboard under 90% of its index, a count
under half of the last saved file's) is not written, but the files that passed
are. The run is then red: the log names each file that was not saved and why,
and so does the manifest. Headlines are the exception: a headlines file with
any rows is always written, because the nightly prune deletes what is not
saved. Its rate is checked against the last run on the same weekday (Sunday
with Sunday, Wednesday with Wednesday), and a rate under half of that makes the
run red with a CHECK FAILED line. If a count has really fallen and should be
accepted, run once with SNAPSHOT_ALLOW_SMALLER set to the thing's name, for
example `SNAPSHOT_ALLOW_SMALLER=profiles` (several: comma separated). On GitHub
the "Run workflow" button takes it as the `allow_smaller` input.

Exit code: 0 when every file was written and read back and passed its checks
(or the day was already done that way), 1 when any file was not saved, a saved
file failed its check, or the snapshot could not be taken, 2 when it was not
told where to write.

Run:
    DATABASE_URL=<copilot_app pooler URL> SNAPSHOT_FOLDER=./snapshots python scripts/snapshot_data.py
"""
from __future__ import annotations

import os
import sys
import traceback
from datetime import date

sys.path.insert(0, ".")  # runnable from repo root

from engine import config  # noqa: F401,E402  (loads .env if present)
from db.session import configure, describe_connection, get_engine  # noqa: E402
from engine import snapshot  # noqa: E402
from engine.time_utils import utcnow  # noqa: E402


def store_from_environment():
    """The store this run writes to, or None if the environment names none."""
    folder = (os.environ.get("SNAPSHOT_FOLDER") or "").strip()
    if folder:
        return snapshot.FolderStore(folder)
    dataset = (os.environ.get("SNAPSHOT_DATASET") or "").strip()
    token = (os.environ.get("HF_SNAPSHOT_TOKEN") or "").strip()
    if dataset and token:
        return snapshot.HubStore(dataset, token=token)
    return None


def main() -> int:
    store = store_from_environment()
    if store is None:
        print("Nowhere to write. Set SNAPSHOT_DATASET and HF_SNAPSHOT_TOKEN (the private dataset and its own "
              "token), or SNAPSHOT_FOLDER for a copy on this machine.", flush=True)
        return 2
    configure()  # DATABASE_URL from env
    print(f"database: {describe_connection()}", flush=True)
    accepted = {name.strip() for name in (os.environ.get("SNAPSHOT_ALLOW_SMALLER") or "").split(",") if name.strip()}
    try:
        with snapshot.read_only(get_engine()) as conn:
            manifest = snapshot.take_snapshot(conn, store, now=utcnow(), code_commit=os.environ.get("GITHUB_SHA"),
                                              allow_smaller=accepted)
    except snapshot.SnapshotError as exc:
        print(f"SNAPSHOT FAILED: {exc}", flush=True)
        return 1
    except Exception as exc:  # noqa: BLE001 - a dropped connection or a refused token must end in a plain line too
        traceback.print_exc()
        print(f"SNAPSHOT FAILED: {type(exc).__name__}: {exc}", flush=True)
        return 1

    day = manifest["snapshot_date"]
    if manifest.get("already_done"):
        print(f"The snapshot for {day} was already taken. Nothing was written.", flush=True)
    else:
        print(f"snapshot {day} (UTC), taken {manifest['taken_at_utc']}, previous run {manifest['previous_run']}",
              flush=True)
    for path, entry in manifest["files"].items():
        print(f"  {path:42} {entry['rows']:>7} rows  {entry['bytes'] / 1024:>9.1f} KB", flush=True)
    for uni, board in manifest["leaderboards"].items():
        print(f"  {uni} leaderboard: {board['rows']} of {board['index_names']} names, generated "
              f"{board['generated_at']}, scored by commit {board['code_commit'] or 'not recorded'}", flush=True)
    news = manifest["headlines"]
    print(f"  headlines after id {news['after_id']} up to {news['max_id']}", flush=True)
    if news.get("note"):
        print(f"  headlines: {news['note']}", flush=True)
    elif news.get("compared_with"):
        was = news["compared_with"]
        weekday = snapshot.WEEKDAYS[date.fromisoformat(day).weekday()]
        print(f"  headlines: {news['rows_per_day']:.1f} a day, against {was['rows_per_day']:.1f} in the last "
              f"{weekday} file ({was['snapshot_date']})", flush=True)
    for thing, counts in (manifest.get("coverage") or {}).items():
        if counts["left_out"]:
            shown = ", ".join(counts["left_out"][:20])
            more = len(counts["left_out"]) - 20
            print(f"  {thing}: {counts['names_written']} of {counts['names_read']} names written; left out: {shown}"
                  + (f" and {more} more" if more > 0 else ""), flush=True)
    skipped = manifest.get("skipped") or []
    for entry in skipped:
        part = f" ({entry['part']})" if entry.get("part") else ""
        print(f"  NOT SAVED {entry['file']}{part}: {entry['reason']}", flush=True)
    flagged = manifest.get("flagged") or []
    for entry in flagged:
        print(f"  CHECK FAILED {entry['file']}: {entry['reason']}", flush=True)
    if not manifest.get("already_done"):
        print(f"{len(manifest['files'])} files written, read back and matched. Manifest: runs/{day}.json", flush=True)
    if skipped:
        short = len({entry["file"] for entry in skipped})
        print(f"SNAPSHOT FAILED: {short} of {len(snapshot.THINGS)} files {'was' if short == 1 else 'were'} not saved"
              f"{', or not in full' if any(entry.get('part') for entry in skipped) else ''}. "
              "What passed was written. The next run tries the rest again.", flush=True)
        return 1
    if flagged:
        print(f"SNAPSHOT FAILED: every file was saved, but {len(flagged)} failed its check (CHECK FAILED above). "
              "Look at the job that fills it.", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
