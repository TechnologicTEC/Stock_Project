# Deploy checklist: the snapshot job

**Written:** 3 Dec 2026 (NZ) | **Deployer:** the owner | **Branch:** `snapshot-job` (not merged, not pushed)

The sixth scheduled job. Twice a week it copies what the platform overwrites or
deletes into dated files in a private Hugging Face dataset. It only reads the
database. Code: `engine/snapshot.py`, `scripts/snapshot_data.py`,
`.github/workflows/snapshot-data.yml`. The monthly second copy:
`scripts/mirror_snapshots.py` and `scripts/setup_snapshot_copy_task.py`.

**Approved for deploy by the owner on 3 Dec 2026, as built,** including the
per-index leaderboard checks and `SNAPSHOT_ALLOW_SMALLER`.

Nothing here is live until the owner does the steps marked **the owner**. Nothing in this
list changes the database, the bots, or the site.

## What goes live

| Thing | Change |
|---|---|
| New workflow | `snapshot-data.yml`: Sunday and Wednesday 15:30 UTC (Monday and Thursday 4:30am NZ in summer; 3:30am in winter) |
| New secret | `HF_SNAPSHOT_TOKEN`: a Hugging Face token that can write to the one dataset only |
| New variable | `SNAPSHOT_DATASET`: the dataset's name, for example `<account>/stock-project-snapshots` |
| Two new timer entries | One per cron line, added by `setup_github_timer.py --apply` |
| One change to an existing job | A leaderboard saved by a job now records `code_commit`. Nothing reads it except the snapshot |
| On the PC only | `HF_SNAPSHOT_READ_TOKEN` in `.env`: a second token that can only read the dataset. It is a different name from the write token on purpose, so the PC never holds the write token under a name the job would use |
| On the PC only | A Windows scheduled task, "Stock_Project snapshot copy", that makes the monthly second copy and writes a log file |

## Before deploying

- [x] **Tests.** Whole suite on this branch: 1,791 passed, 12 skipped (the skipped ones need a scratch Postgres).
- [x] **Trial run against production,** read-only, as `copilot_app`, writing to a
      folder on the PC (3 Dec, 4:52pm NZ): 7 files, read back and matched, 32
      seconds. 898 leaderboard rows, 900 member rows, 4,109 recommendation rows,
      1,052 profiles, 49,782 headlines, 997 names' current values, 2 validation
      results. 8.5 MB in all.
- [x] **Code review** done; 9 of its 10 findings are fixed. The last is the
      unticked box below.
- [x] **Decided by the owner (3 Dec): save what passed.** A file that fails a check
      is not written, and the run still goes red. The files that passed are
      written. The manifest lists every skipped file and why. Headlines are
      picked up from the last headlines file that was saved, so a skipped run
      loses none. The "under half" check compares with the last saved file of
      that kind.
- [x] **Decided by the owner (10 Dec): headlines are always saved, and judged
      against the same weekday.** A refused headlines file was lost once the
      prune deleted its rows, and a Wednesday run was being measured against a
      Sunday's weekly burst. A rate under half of the last same-weekday file's
      still makes the run red (CHECK FAILED); the first run on a weekday says
      it had nothing to compare with and is not red. A hand run can pass
      `allow_smaller` from the "Run workflow" button.
- [x] **The job checks who it is before it reads anything.** It stops unless
      it is connected as `copilot_app`, that role cannot bypass row-level
      security, and the database has made the transaction read-only. Checked
      on the real database on 3 Dec: the owner role was refused ("connected as
      postgres, not as copilot_app"), and `copilot_app` passed.
- [x] **The Hugging Face store has run against the real service** (3 Dec,
      10:14pm NZ, from the owner's PC). The first run wrote 7 files, read them back
      and matched. The second said "already taken. Nothing was written." A
      run with the read-only token by mistake was refused by Hugging Face
      (403) and wrote nothing.
- [ ] **The scheduled-task setup has never created a real task.** Its tests use
      a stand-in for Windows' `schtasks` that prints a task back the way the
      real one was seen to. The preview was run for real on this PC (it
      changes nothing). The setup steps below are the real test: `--apply`
      reads the task back and fails if Windows did not keep what was asked.
- [ ] **The Postgres-only tests have not been run** (`TEST_POSTGRES_URL` is not
      set on this PC). The trial runs exercised the same queries and the same
      startup check on production. The untested part is that a write on the
      job's connection is refused by the database.

## Deploy steps, in order

1. [x] **the owner: create the private dataset** (done 3 Dec) on Hugging Face (type: Dataset,
       visibility: Private).
2. [x] **the owner: create two fine-grained tokens** (done 3 Dec) on Hugging Face, both limited
       to that one dataset, neither with any access to the Space.
       - A **write** token. It goes into GitHub only (step 3).
       - A **read-only** token. It goes into `.env` on the PC only, as
         `HF_SNAPSHOT_READ_TOKEN` (see "The monthly second copy").
3. [x] **the owner: store them in GitHub** (done 3 Dec; step 9 proves the secret holds the write token)**.** The first command asks for the token and
       hides it as you type.

       ```powershell
       gh secret set HF_SNAPSHOT_TOKEN -R TechnologicTEC/Stock_Project
       ```

       ```powershell
       gh variable set SNAPSHOT_DATASET -R TechnologicTEC/Stock_Project --body "<account>/<dataset-name>"
       ```

4. [x] **the owner: first real run, from this branch, on the PC** (done 3 Dec: 7 files)**.** This is the first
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
5. [x] **Run it a second time straight away** (done 3 Dec)**.** Expect: "already taken. Nothing
       was written." This shows a file is not overwritten.
6. [x] **Check the second copy works** (done 3 Dec: 8 files in the personal OneDrive folder) (it reads everything back and checks
       each hash). Do the one-time setup in "The monthly second copy" first,
       so the read-only token is in `.env`. Then:

       ```powershell
       python scripts/mirror_snapshots.py --to "$env:OneDriveConsumer\Stock_Project_snapshots"
       ```

       Expect one line: "1 runs, 7 data files. Copied 8, already there and
       checked 0."

7. [ ] **Merged into `main` on 3 Dec (not pushed). The owner: push to GitHub.** From then
       on GitHub's own schedule can start the job.
8. [ ] **the owner: add the two timer entries.** Preview first, then apply.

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
- [ ] **Monthly second copy: a scheduled task on the owner's PC, writing to his
      personal OneDrive** (decided 3 Dec). See the next section.
- [ ] **Friday 1 Jan 2027, after 10:00am on the PC's clock** (or the next time
      the PC is on and signed in): the task's first timed run. The log should
      have a new line that says OK.

## The monthly second copy

The same Hugging Face account hosts the site, so once a month the whole dataset
is copied to a folder on the owner's PC and every file is checked. Decided by the owner
on 3 Dec:

- The folder is in his **personal** OneDrive: `C:\Users\<user>\OneDrive`,
  which Windows calls `$env:OneDriveConsumer`. This PC also has a second
  OneDrive, and `$env:OneDrive` points at that one, so the commands below do
  not use `$env:OneDrive`. OneDrive then keeps a third copy in the cloud.
- A **Windows scheduled task** runs it, with "run task as soon as possible
  after a scheduled start is missed", and it writes a **log file**.
- The PC reads the dataset with its own read-only token, named
  **`HF_SNAPSHOT_READ_TOKEN`**. The copy script never uses the write token.

### One-time setup (the owner)

1. [x] Add two lines to `.env` on the PC (it is not in git; done 3 Dec):
       `SNAPSHOT_DATASET=<account>/<dataset-name>` and
       `HF_SNAPSHOT_READ_TOKEN=<the read-only token>`.
       Do not put `HF_SNAPSHOT_TOKEN` (the write token) in `.env`.
2. [ ] In OneDrive, set the folder to "Always keep on this device" once it
       exists, so every file is really on the PC and can be checked.
3. [x] Run the copy once by hand (deploy step 6; done 3 Dec). It creates the folder.
4. [ ] Preview the task. This changes nothing.

       ```powershell
       python scripts/setup_snapshot_copy_task.py --to "$env:OneDriveConsumer\Stock_Project_snapshots"
       ```

       Expect: "Would create the task", then "catches up after a missed
       start: yes", the Python it will run, the folder and the log file.
5. [ ] Create the task. It needs no administrator window.

       ```powershell
       python scripts/setup_snapshot_copy_task.py --to "$env:OneDriveConsumer\Stock_Project_snapshots" --apply
       ```

       Expect: "created, read back and matched". A line starting
       `TASK NOT SET UP AS ASKED:` means Windows refused it or changed it; it
       says which.
6. [ ] Start it once now, to prove the task itself works and not only the
       script.

       ```powershell
       schtasks /Run /TN "Stock_Project snapshot copy"
       ```

7. [ ] Read the log. Give it a minute first.

       ```powershell
       Get-Content "$env:OneDriveConsumer\Stock_Project_snapshot_copy_log.txt" -Tail 5
       ```

       Expect a new line with the time, `OK`, and "Copied 0, already there and
       checked 8" (step 3 already copied everything).

### What the task does

- **When:** the first of each month at 10:00am on the PC's clock. If the PC
  was off or asleep then, it runs the next time the PC is on and the owner is
  signed in.
- **As whom:** the signed-in user, with no extra rights. It does not run while
  nobody is signed in. No password and no token is stored in the task.
- **What it runs:** `scripts/mirror_snapshots.py` from this repo folder, with
  the Python that set it up. If the repo folder or that Python moves, run
  step 5 again.
- **If a run fails:** Windows tries again an hour later, up to three times.
  Each try adds its own line to the log.
- **The log:** `Stock_Project_snapshot_copy_log.txt`, beside the copy folder
  in the personal OneDrive. One line per run, never overwritten:

  ```
  2027-01-01 10:00:07 +1300  OK  9 runs, 63 data files. Copied 64, already there and checked 8. Copy: C:\...
  2027-02-01 10:00:05 +1300  FAILED  SECOND COPY FAILED: profiles/2026-12-06.parquet: the copy does not match its manifest
  ```

  A month with no line means the task did not run at all.

### What the copy checks

- It adds what the folder does not have and never overwrites a file.
- It checks every file, in the dataset and in the folder, against the hash in
  its run's manifest.
- It ends in `SECOND COPY FAILED:` and a failing exit if the dataset has lost
  a run or a file, or if any file does not match.
- `Nowhere to read from` means `.env` lacks `SNAPSHOT_DATASET` or
  `HF_SNAPSHOT_READ_TOKEN`.

### Checking or removing the task

```powershell
python scripts/setup_snapshot_copy_task.py --to "$env:OneDriveConsumer\Stock_Project_snapshots" --status
```

```powershell
python scripts/setup_snapshot_copy_task.py --to "$env:OneDriveConsumer\Stock_Project_snapshots" --remove
```

To run the copy by hand at any time:

```powershell
python scripts/mirror_snapshots.py --to "$env:OneDriveConsumer\Stock_Project_snapshots"
```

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
| `CHECK FAILED headlines/...: N rows a day, under half of the last <weekday> file's M (<date>). The file was saved.` | Far fewer headlines than the last run on the same weekday. Nothing is lost: the file was saved | Look at the job that adds headlines (the weekend screens for a Sunday run, the nightly warm-up for a Wednesday run). If the level has really fallen, see below |
| `headlines: no earlier headlines file from a <weekday> run to compare with` | The first saved run on that weekday (a hand run, or a backup run that crossed midnight UTC). Not a failure | Nothing |
| `connected as <role>, not as copilot_app` | The job was given the wrong database address | Check the `APP_DATABASE_URL` secret. Nothing was read |
| `the transaction is not read-only` | The database did not make the transaction read-only | Do not work around it. Nothing was read |
| `read back differs from what was written` | The store did not keep what was sent | Run it again; if it repeats, check Hugging Face |
| `already there and cannot be read` | A damaged file from a run that stopped | Look at that file. The job will not overwrite it |
| `Nowhere to write` | The secret or the variable is missing | Step 3 |

A leaderboard lasts a week and a headline about ten days, so one failed run
loses nothing. Two in a row can.

**Headlines are judged against the same weekday** (since 10 Dec 2026). The two
weekend screens add about 26,000 headlines; the nightly warm-up about 1,000 a
night. The Sunday run catches the screens and the Wednesday run never does, so
a Wednesday measured against a Sunday always looked broken (9 and 10 Dec 2026:
752 and 815 a day against 9,439). A headlines file with any rows is now always
saved, since the nightly prune deletes what is not; a low rate only makes the
run red.

**If a count has really fallen.** The "under half" check keeps comparing with
the last file that was saved, so it keeps failing until a person accepts the
new level. To accept it for one run, name the thing. On GitHub: Actions,
"Snapshot (keep what gets overwritten)", "Run workflow", and type the name in
`allow_smaller` (or `gh workflow run snapshot-data.yml -R TechnologicTEC/Stock_Project -f allow_smaller=profiles`).
Or from the PC, with the write token set as in step 4:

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
The scheduled task on the PC is separate: remove it with `--remove` (above).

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
