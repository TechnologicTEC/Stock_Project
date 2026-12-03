# Deploy checklist: the snapshot job

**Written:** 3 Dec 2026 (NZ) | **Deployer:** Tane | **Branch:** `snapshot-job` (not merged, not pushed)

The sixth scheduled job. Twice a week it copies what the platform overwrites or
deletes into dated files in a private Hugging Face dataset. It only reads the
database. Code: `engine/snapshot.py`, `scripts/snapshot_data.py`,
`.github/workflows/snapshot-data.yml`.

Nothing here is live until Tane does the steps marked **Tane**. Nothing in this
list changes the database, the bots, or the site.

## What goes live

| Thing | Change |
|---|---|
| New workflow | `snapshot-data.yml`: Sunday and Wednesday 15:30 UTC (Monday and Thursday 4:30am NZ in summer; 3:30am in winter) |
| New secret | `HF_SNAPSHOT_TOKEN`: a Hugging Face token that can write to the one dataset only |
| New variable | `SNAPSHOT_DATASET`: the dataset's name, for example `<account>/stock-project-snapshots` |
| Two new timer entries | One per cron line, added by `setup_github_timer.py --apply` |
| One change to an existing job | A leaderboard saved by a job now records `code_commit`. Nothing reads it except the snapshot |

## Before deploying

- [x] **Tests.** Whole suite on this branch: 1,772 passed, 12 skipped (the skipped ones need a scratch Postgres).
- [x] **Trial run against production,** read-only, as `copilot_app`, writing to a
      folder on the PC (3 Dec, 4:52pm NZ): 7 files, read back and matched, 32
      seconds. 898 leaderboard rows, 900 member rows, 4,109 recommendation rows,
      1,052 profiles, 49,782 headlines, 997 names' current values, 2 validation
      results. 8.5 MB in all.
- [x] **Code review** done; 9 of its 10 findings are fixed. The last is the
      unticked box below.
- [x] **Decided by Tane (3 Dec): save what passed.** A file that fails a check
      is not written, and the run still goes red. The files that passed are
      written. The manifest lists every skipped file and why. Headlines are
      picked up from the last headlines file that was saved, so a skipped run
      loses none. The "under half" check compares with the last saved file of
      that kind.
- [x] **The job checks who it is before it reads anything.** It stops unless
      it is connected as `copilot_app`, that role cannot bypass row-level
      security, and the database has made the transaction read-only. Checked
      on the real database on 3 Dec: the owner role was refused ("connected as
      postgres, not as copilot_app"), and `copilot_app` passed.
- [ ] **The Hugging Face store has never run against the real service.** The
      tests use a stand-in that checks call names against the installed
      library. Step 4 below is the real test, and it comes before the merge.
- [ ] **The Postgres-only tests have not been run** (`TEST_POSTGRES_URL` is not
      set on this PC). The trial runs exercised the same queries and the same
      startup check on production. The untested part is that a write on the
      job's connection is refused by the database.

## Deploy steps, in order

1. [ ] **Tane: create the private dataset** on Hugging Face (type: Dataset,
       visibility: Private).
2. [ ] **Tane: create a fine-grained token** on Hugging Face with write access
       to that one dataset and nothing else. No access to the Space.
3. [ ] **Tane: store them in GitHub.** The first command asks for the token and
       hides it as you type.

       ```powershell
       gh secret set HF_SNAPSHOT_TOKEN -R TechnologicTEC/Stock_Project
       ```

       ```powershell
       gh variable set SNAPSHOT_DATASET -R TechnologicTEC/Stock_Project --body "<account>/<dataset-name>"
       ```

4. [ ] **Tane: first real run, from this branch, on the PC.** This is the first
       time the Hugging Face store meets the real service. It reads production
       as `copilot_app`, read-only, and writes the first snapshot. Set the two
       values for this window only, then run it.

       ```powershell
       $env:SNAPSHOT_DATASET = "<account>/<dataset-name>"
       ```

       ```powershell
       $env:HF_SNAPSHOT_TOKEN = Read-Host "Token"
       ```

       ```powershell
       python scripts/snapshot_data.py
       ```

       Expect: seven file lines, then "7 files written, read back and matched".
       On Hugging Face the dataset then holds seven folders and `runs/<date>.json`.
5. [ ] **Run it a second time straight away.** Expect: "already taken. Nothing
       was written." This shows a file is not overwritten.
6. [ ] **Check the second copy works** (it reads everything back and checks
       each hash):

       ```powershell
       python scripts/mirror_snapshots.py --to <a folder outside the repo>
       ```

7. [ ] **Tane: merge `snapshot-job` into `main` and push to GitHub.** From then
       on GitHub's own schedule can start the job.
8. [ ] **Tane: add the two timer entries.** Preview first, then apply.

       ```powershell
       python scripts/setup_github_timer.py
       ```

       ```powershell
       python scripts/setup_github_timer.py --apply
       ```

       The preview should list two new jobs, both for `snapshot-data.yml`, and
       no removals.
9. [ ] **One manual run on GitHub,** to prove the workflow, the secret and the
       variable. On the same UTC day as step 4 it will say "already taken",
       which is a pass.

       ```powershell
       gh workflow run snapshot-data.yml -R TechnologicTEC/Stock_Project
       ```

       ```powershell
       gh run list -R TechnologicTEC/Stock_Project --workflow snapshot-data.yml --limit 3
       ```

The Space does not need a deploy for this. The job does not run there.

## After deploying

- [ ] **Monday 7 Dec, after 4:30am NZ:** the first timed run. Its title ends
      "(timer 30 15 * * 0)". Its log should show both leaderboards generated on
      5 and 6 Dec (UTC). Each says "scored by commit" with a real commit only
      if the merge went in before that weekend's screens (the first starts
      Sunday 2:10am NZ). Otherwise it says "not recorded" until the next week.
- [ ] **Thursday 10 Dec:** the second timed run. Its headlines file should hold
      only headlines newer than Monday's.
- [ ] Add the job to the daily log check, so a failed run is seen.
- [ ] **Monthly second copy: a folder on Tane's PC, inside OneDrive** (decided
      3 Dec). See the next section.

## The monthly second copy

The same Hugging Face account hosts the site, so once a month the whole dataset
is copied to a folder inside OneDrive on Tane's PC. OneDrive then keeps a third
copy in the cloud.

One-time setup, **Tane**:

1. [ ] Create a second fine-grained Hugging Face token that can only **read**
       that one dataset. The PC never needs the write token.
2. [ ] Add two lines to `.env` on the PC (it is not in git):
       `SNAPSHOT_DATASET=<account>/<dataset-name>` and
       `HF_SNAPSHOT_TOKEN=<the read-only token>`.
3. [ ] In OneDrive, set the folder to "Always keep on this device", so every
       file is really on the PC and can be checked.

Each month:

```powershell
python scripts/mirror_snapshots.py --to "$env:OneDrive\Stock_Project_snapshots"
```

- It adds what the folder does not have and never overwrites a file.
- It checks every file, in the dataset and in the folder, against the hash in
  its run's manifest.
- It ends in `SECOND COPY FAILED:` and a red exit if the dataset has lost a
  run or a file, or if any file does not match.
- [ ] **Tane decides:** run it by hand on the first of the month, or have it
      added as a monthly scheduled task on the PC. Nothing is scheduled yet.

## What a failed run looks like

The run goes red and its log ends with one line starting `SNAPSHOT FAILED:`.

When a file fails a check, the log has a `NOT SAVED <file>: <reason>` line for
it, the other files are still written, and the manifest lists the skip. The
next run tries the skipped file again.

| Line | Meaning | What to do |
|---|---|---|
| `NOT SAVED <file>: 0 rows` | That read came back empty | Look at the job that fills it (the warm-up for headlines, the screen for leaderboards) |
| `NOT SAVED leaderboard/... (<index>): N of M names, under 90%` | That index's weekend screen was incomplete. The other index is still saved | Fix the screen; the Wednesday run tries again |
| `NOT SAVED leaderboard/... (<index>): no leaderboard in the database` | That index has no stored ranking | Run its screen |
| `NOT SAVED <file>: N rows, under half of the last saved file's M (<date>)` | A read is much smaller than the last one saved | Check whether the data really shrank. If it did, see below |
| `connected as <role>, not as copilot_app` | The job was given the wrong database address | Check the `APP_DATABASE_URL` secret. Nothing was read |
| `the transaction is not read-only` | The database did not make the transaction read-only | Do not work around it. Nothing was read |
| `read back differs from what was written` | The store did not keep what was sent | Run it again; if it repeats, check Hugging Face |
| `already there and cannot be read` | A damaged file from a run that stopped | Look at that file. The job will not overwrite it |
| `Nowhere to write` | The secret or the variable is missing | Step 3 |

A leaderboard lasts a week and a headline about ten days, so one failed run
loses nothing. Two in a row can.

**If a count has really fallen.** The "under half" check keeps comparing with
the last file that was saved, so it keeps failing until a person accepts the
new level. To accept it for one run, name the thing. From the PC, with the
write token set as in step 4:

```powershell
$env:SNAPSHOT_ALLOW_SMALLER = "profiles"
```

```powershell
python scripts/snapshot_data.py
```

The manifest records that the smaller count was accepted. Later runs compare
with that file.

## Rolling back

The job writes nowhere but its own dataset, so stopping it is safe at any time.

1. Stop it at once: `gh workflow disable snapshot-data.yml -R TechnologicTEC/Stock_Project`
2. To remove it: revert the merge on `main`, push, then run
   `python scripts/setup_github_timer.py --apply`. Its preview should list the
   two snapshot jobs as removals.
3. The dataset can be kept or deleted. Nothing reads it yet.
4. `code_commit` in a saved leaderboard is harmless if left.

Roll back if: a run changes anything in the database (it cannot; it would mean
the read-only guard failed), a run takes more than a few minutes, or the
database's data-transfer use jumps.

## Limits

- **Database reads.** The first run reads the whole headlines table (about
  20 MB). Later runs read only new headlines. The 5 GB monthly allowance is not
  at risk.
- **Storage.** About 8.5 MB for the first snapshot. The proposal's estimate was
  about 185 MB a year, plus about 80 MB a year for the current values at two
  full copies a week (0.76 MB each, measured in the trial run). Hugging Face allows 100 GB of private storage on a free
  account (read 3 Dec 2026).
- **What a snapshot cannot recover.** A headline fetched late and deleted
  between two runs, 3 or 4 days apart, is not saved.
- **Leaderboards made before this change** carry no `code_commit`. Their
  snapshot says "not recorded".
