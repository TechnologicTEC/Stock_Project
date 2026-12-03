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

- [x] **Tests.** Whole suite on this branch: 1,765 passed, 11 skipped (the 11 need a scratch Postgres).
- [x] **Trial run against production,** read-only, as `copilot_app`, writing to a
      folder on the PC (3 Dec, 4:52pm NZ): 7 files, read back and matched, 32
      seconds. 898 leaderboard rows, 900 member rows, 4,109 recommendation rows,
      1,052 profiles, 49,782 headlines, 997 names' current values, 2 validation
      results. 8.5 MB in all.
- [x] **Code review** done; 8 of its 10 findings fixed. The other two are the
      next two boxes.
- [ ] **Tane decides: should one empty file stop everything being saved?** As
      built, yes: any empty file fails the run before anything is written. So a
      week with no new headlines would also lose that week's leaderboards. The
      alternative: still fail the run, but write the files that passed.
- [ ] **The Hugging Face store has never run against the real service.** The
      tests use a stand-in that checks call names against the installed
      library. Step 4 below is the real test, and it comes before the merge.
- [ ] **The Postgres-only test has not been run** (`TEST_POSTGRES_URL` is not
      set on this PC). The trial run above exercised the same query on
      production. The untested part is that a write is refused.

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
- [ ] **Monthly second copy.** Tane picks where: a folder on the PC, or a
      private GitHub repository. The script is the same either way
      (`scripts/mirror_snapshots.py --to <folder>`). It fails if the dataset has
      lost a run or a file, or if any file does not match its manifest.

## What a failed run looks like

The run goes red and its log ends with one line starting `SNAPSHOT FAILED:`.

| Line | Meaning | What to do |
|---|---|---|
| `<thing>: 0 rows` | That read came back empty | Look at the job that fills it (the warm-up for headlines, the screen for leaderboards) |
| `<index> leaderboard has N of M names, under 90%` | The weekend screen was incomplete | Fix the screen; the Wednesday run tries again |
| `<thing>: N rows, under half of the last run's M` | A read is much smaller than last time | Check whether the data really shrank |
| `read back differs from what was written` | The store did not keep what was sent | Run it again; if it repeats, check Hugging Face |
| `already there and cannot be read` | A damaged file from a run that stopped | Look at that file. The job will not overwrite it |
| `Nowhere to write` | The secret or the variable is missing | Step 3 |

A leaderboard lasts a week and a headline about ten days, so one failed run
loses nothing. Two in a row can.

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
