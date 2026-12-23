---
type: decision
status: proposed
options: [database tables, Supabase Storage, private Hugging Face dataset, private GitHub repository, defer]
chosen:
---

# Snapshot job: proposal (Phase 0, Step 7)

Written 3 Dec 2026. **Design only. Nothing is built or scheduled.** Building it
needs a production code change, a sixth scheduled job, one new secret and one
new store, so it is a "stop and ask". Sizes below are measured
(`snapshot_sizes.py` -> `results/snapshot_sizes.json`).

## Bottom line

- **Every week the platform throws away about 900 scores and about 20,000
  headlines.** The weekly leaderboard is overwritten, and headlines are deleted
  after 10 days. None of it can be rebuilt later.
- **This is the data the research most needs.** The live six-factor score has no
  clean test left except forward data, and Step 6 could only check the bots
  against four days of runs because earlier leaderboards were gone.
- **A year of snapshots is small: about 185 MB as compressed files,** or about
  50 MB without headline web addresses.
- **It cannot go in the production database.** Headlines alone would need about
  1.3 GB a year there, and the database has 137 MB of room.
- **I recommend a private Hugging Face dataset,** written twice a week by a small
  read-only job. A private GitHub repository is a close second.

## What is being lost today

| Thing | Today | Lost each week |
|---|---|---|
| Leaderboard: score, rank, label and six factor scores for each name | One stored copy per index, overwritten every weekend | 898 rows |
| Analyst recommendation counts | Finnhub returns about 4 months per name (4,105 rows for 1,051 names); older months drop off | The oldest month, as it ages out |
| Company profile: sector, market cap, name | Latest only | Any change of sector label |
| Headlines with their FinBERT score | Deleted once older than 10 days | About 20,000 rows |
| Monthly validation result | Overwritten each month | One result a month |

The headline figure is the week of 23 Nov: 20,045 headlines across 903 names.
Earlier weeks in the table are already partly deleted, so that week is the only
full one.

## What a snapshot would hold, and its size

| Thing | Rows per snapshot | Compressed file | A year |
|---|---|---|---|
| Leaderboards (both indexes) | 898 | 28 KB | 1.5 MB |
| Analyst recommendations | 4,105 | 42 KB | 2.2 MB |
| Company profiles | 1,051 | 42 KB | 2.2 MB |
| Headlines, with web address | about 20,000 | 3.4 MB | 179 MB |
| Headlines, without web address | about 20,000 | 0.8 MB | 44 MB |
| Validation result | 1 | 3 KB | under 0.1 MB |

- A headline row is 172 bytes compressed with its web address and 42 without
  (measured on 5,000 real rows). The address is 197 characters on average; the
  headline itself is 74.
- The same headline row costs 1,286 bytes in the production database today.
  At 20,000 a week that is about 1.3 GB a year.
- "A year" for the small items assumes a full copy every week. Storing only
  what changed would be smaller still.

### Left out, and why

| Thing | Why it is not in the snapshot |
|---|---|
| Analyst price targets | Finnhub's free plan refuses them. There is nothing to capture. |
| Short interest | FINRA publishes it with history, so it can be fetched later. Believed, not checked here; WS-11 should confirm. |
| Insider data | The SEC's Form 4 filings are dated and free (WS-08). |
| Prices and fundamentals | Rebuilt from Alpaca and SEC filings, as Phase 0 already does. |
| Bot journal, equity, creator mentions | Already kept in full; nothing is overwritten. |
| Index lists | Their history is in git. |

### One optional extra

The raw numbers the live score read for each name (its P/E, margins and so on,
about 20 per name, from Finnhub). Research rebuilds scores from SEC filings,
which are not the same numbers Finnhub served that week. Keeping them would let
a live score be explained exactly, later. Not measured; my estimate is under
100 KB a week. It needs a little more code than copying what is already stored.

## How the job would work

- **Reads only.** It connects to the database with the app's own role and only
  selects. It writes to the store, never to the database.
- **One dated file per thing per run,** for example
  `leaderboard/2026-12-06.parquet`. A file is never overwritten: if that date's
  file exists, the job leaves it.
- **Twice a week.** Monday 4:30am NZ (Sunday 15:30 UTC), after the weekend's two
  screens, and Thursday 4:30am NZ. The second run is the safety net: a
  leaderboard lasts a week and a headline lasts 10 days, so one failed run
  loses nothing. PROGRAM.md says "daily"; the measured retention means twice a
  week captures everything, in two runs instead of seven. (In the NZ winter the
  same UTC times fall an hour earlier.)
- **Started the same way as the other jobs:** a Supabase timer starts a GitHub
  workflow, with GitHub's own schedule as the backup. It would be the sixth
  job. After adding it, `python scripts/setup_github_timer.py --apply` has to
  be run once.
- **Fails loudly.** It prints rows written per thing. It exits with an error if
  a leaderboard has under 90% of its index (the bots' own rule), or if anything
  it expected is empty.
- **Size of the change:** about 200 lines and their tests, one workflow file,
  one new secret.

## Where to keep it

**The decision:** where the snapshot files live. Not being decided here: what
goes in them (above), or whether to build it at all.

**Dealbreakers** (an option that hits one is out, whatever its total):
it must be free; it must not be able to push the database past 500 MB; and it
must be private, because headlines are other people's text.

| Option | Verdict on dealbreakers |
|---|---|
| A. New tables in the production database | **Out.** Headlines need about 1.3 GB a year; 137 MB is free. |
| B. Supabase Storage (files beside the database) | Passes |
| C. Private Hugging Face dataset | Passes |
| D. Private GitHub repository | Passes |
| E. Defer | Passes, at the cost of about 900 scores and 20,000 headlines every week it waits |

**Criteria and weights (1 to 5).** These are my proposal from what the program
says matters. Change any weight and I will rescore.

| Criterion | Weight |
|---|---|
| Stays free with room for years | 5 |
| History is hard to overwrite or lose | 5 |
| No risk to the live site | 5 |
| Little new setup, few new secrets | 3 |
| Easy for research to read | 3 |

**Scores (1 to 5) with the reason for each.**

| Criterion | B. Supabase Storage | C. Hugging Face dataset | D. GitHub repository |
|---|---|---|---|
| Free, with room | 3: 1 GB in all, about 5 years | 5: 100 GB private | 3: best kept under 1 GB, about 5 years |
| History hard to lose | 3: files can be overwritten; same project as the database | 4: every change is a dated commit; separate from the database | 4: every change is a dated commit; separate from the database |
| No risk to the live site | 4: own quota, but shares the project's data-transfer allowance | 5: separate service | 5: separate service |
| Little setup | 2: needs a storage key, a powerful secret | 3: one dataset, one token limited to it | 3: one repository, one key limited to it |
| Easy to read | 3: through its file interface | 5: read straight into pandas or DuckDB | 4: pull the repository |
| **Weighted total (of 105)** | **65** | **94** | **81** |

Arithmetic, for C: 5x5 + 4x5 + 5x5 + 3x3 + 5x3 = 25 + 20 + 25 + 9 + 15 = 94.

**Where the scores come from.**

| Score | Evidence |
|---|---|
| Supabase Storage: 1 GB, 50 MB a file | Supabase's pricing page and file-limits page, read 3 Dec 2026 |
| Hugging Face: 100 GB private on a free account | Hugging Face Hub "Storage limits" page, read 3 Dec 2026 |
| GitHub: ideally under 1 GB, 100 MB a file | GitHub's "About large files" page, read 3 Dec 2026 |
| "About 5 years" | 185 MB a year, measured above |
| Database has 137 MB free | Measured 3 Dec 2026 (363.0 of 500 MB) |
| Setup and ease of reading | My judgement, not measured |

Two things are my knowledge, not re-checked today: that free GitHub accounts
may have private repositories, and that blocking a rewrite of history on a
private repository needs a paid GitHub plan (which is why D scores 4, not 5,
on history).

File sizes here are in millions of bytes; the database figures are in the
unit Postgres prints, which is about 5% larger. The gap changes no conclusion.

**What would flip it.**

- **No single change flips it.** Dropping the web addresses cuts a year from
  185 MB to about 50 MB, so GitHub's room lasts about 20 years and its first
  score rises from 3 to 5. That brings it to 91, still under 94.
- **Two changes together do.** Hugging Face already hosts the site: if that
  account had a problem, the site and the snapshots would be hit together. If
  that worry lowers its "hard to lose" score from 4 to 3, it totals 89, and
  GitHub without web addresses (91) is ahead.
- GitHub holds the code and the jobs, so it carries the same kind of risk in
  a different place.

**Recommendation: C, a private Hugging Face dataset.** It has the most room by
far, it is the easiest to read from, and it is separate from the database.
D is a sound second choice.

**A first step that can be undone:** create the private dataset and write one
snapshot by hand. If it is the wrong place, delete it; nothing else depends on
it yet.

## Until this is decided

Each week that passes loses that week's scores. The next leaderboards are
written on Sunday 6 Dec and Monday 7 Dec, NZ time. As on 2 Dec, I can take a
read-only copy to this PC by hand each week if asked. That is a stopgap: it
depends on someone remembering.

## What I need from the owner

1. Build it, or not.
2. Where to keep it: C (recommended), D or B.
3. Headlines with their web addresses (179 MB a year) or without (44 MB).
4. The optional extra (the raw numbers the score read): yes or no.
5. Twice a week (recommended) or daily.
