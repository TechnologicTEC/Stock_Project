# Rules that hold for every research session

These are the owner's standing rules for work in `research/`. A starter prompt
says "follow research/RULES.md" instead of repeating them. Where a rule here
and `research/PROGRAM.md` differ, ask. Moved here from the starter prompts on
7 Dec 2026; each section headed "Added on" holds what was added that day
(this line corrected on 14 Dec 2026: it said "the last section").

## Where the work happens

- **From Phase 2 on, work reaches `main` by pull request, merged with a merge
  commit, never squashed. One pull request for each finished piece of work**
  (the owner, 22 Dec 2026). A session commits on its own branch, in its own
  worktree under the main folder's `.claude/worktrees/`. No session commits
  straight to `main`, the lead included.
- **Who pushes** (the owner, 26 Dec 2026; until then he made every push and
  opened every pull request):
  - When a piece of work is finished and every ruling on it is carried out,
    its session may push its own branch and open one pull request with a title
    and description.
  - Before that, every commit and message on the branch is searched for what
    these rules keep out. Anything found: stop, no push.
  - A session never merges, never pushes to `main` or to the Space, never uses
    `--force` or `--tags`, never skips a hook, and adds no attribution. The
    owner decides every merge.
  - Work that stops for rulings is not finished, so it is not pushed. A
    workstream's branch is finished when the lead has checked it and added its
    last commit.
- **Every commit on a branch becomes public** (the owner, 22 Dec 2026), because a
  merge commit carries the whole branch. So no commit or commit message holds
  the owner's email, a path on this PC, usage figures, a session id or anything per
  account. Removing it in a later commit is not enough: stop and tell the owner
  before any push.
- **No commit holds the owner's name, or anything else personal** (the owner,
  23 Dec 2026): not its author, not its message, and not a line it adds. The
  same goes for a pull request's title and description. Commits are made as
  `Technologic`, with GitHub's no-reply address, set for this repository on
  this PC: do not change it. A new line says "the owner", as in "(the owner,
  23 Dec 2026)", and a starter prompt or a request says it too.
- **The files on `main` were cleaned of the name that day**: the archives, the
  settled registry entries and the result files too. It is the one time their
  words were changed, on the owner's word and by the name alone; a result file
  is still never written over. The name stays in 12 files: five ruling tables
  and one result file whose hashes a result records, and WS-06's six run
  files, which the registry's check refuses if changed. Do not copy it from
  there into a new line.
- Do not switch the main folder's branch.
- Phases 0 and 1 came before this rule: each was squashed into one commit on
  `main`. Their full branches are tagged locally, `research/phase-0-archive`
  and `research/phase-1-archive`. Those tags are never pushed.
- Every research script starts on the lab's scratch database:
  `guard.use_scratch(paths.scratch_db())` (`research.lab0.guard`,
  `research.lab.paths`), or `pull.start_up()` / `pull.start_up_sec()` for a
  pull. With no path, `use_scratch` opens the working copy's own file, which
  is an empty one in a new worktree.
- To run a lab script from the working copy, set `RESEARCH_DATA_ROOT` to the
  main folder's `research/data`. For a pull, set `RESEARCH_ENV_FILE` to the
  main folder's `.env`. A price pull reads only the two Alpaca market-data key
  lines from it; an SEC step reads only `EDGAR_USER_AGENT`. Nothing else, ever.

## Outside sources

- Alpaca: read only, only between noon and midnight NZ, at most 100 calls a
  minute.
- SEC: 0.11 s apart, one script at a time.
- A dry run with the call count first, shown to the owner. A dry run makes no call
  (`pull.no_network`; every new script with a dry run is wrapped in
  `no_network_on_a_dry_run`). Where a dry run says a list is not saved, fetch
  the lists first and count again.
- No Finnhub call without asking.
- Production is read-only, through `research/lab0/prod_read.py` only, and not
  from the working copy (it may not read production's address). No production
  code, schema, bot, schedule or data change without asking.

## The locks

- **The lock on 2016-2021 lifted on 10 Dec 2026, with `WS00-H2016`'s result
  recorded** (the owner, 10 Dec 2026; registry `ws-00.yaml`). Returns and scores
  dated before 1 September 2021 may now be computed and read;
  the lab's returns function hands them out. `CLAUDE.md` says the same, since
  the Phase 1 merge (22 Dec 2026).
- **The lockbox, June 2024 on, stays locked until a new ruling opens it**
  (ruling L11, 31 Dec 2026): no new feature gets a return entered in a month
  from June 2024 on. The lab's returns function refuses one.
- **`WS00-H2016` has run. No re-run and no variation of any kind** (the owner, 10
  Dec 2026). Neither stage of `ws00_h2016_run.py` is called again, not even
  to watch it refuse. Its result stands as recorded, with the data it ran on,
  whatever is later found or fixed in the lab's tables. The S&P 400's
  sector-neutral figure (t -2.06) gets no follow-up of any kind on that
  window.
- `research/lab0` is not edited without the owner's go. The biotech sector fix is
  a production fix: it is brought to him with what it would touch, and
  nothing is changed before his word.

## How a measurement is made

- A rule, tolerance or sample is written down and committed before the data
  it judges is read. If a check fails, stop and bring the owner what failed. Keep
  every run's result file. Do not change a rule to make a check pass.
- A result file is never written over: scripts write through
  `research.lab.results.write_new`. To run a script again, rename its earlier
  result (`_run1`, ...) and commit it first, with a line saying why it is
  run again.
- Measure a suggestion before you put it to the owner. Do not adopt a rule he has
  not chosen.
- A company is never guessed, and a guess from amounts is not a finding. A
  label made for scoring is not a finding either. Look for an earlier
  measurement before calling something new. Count the plain word as a check
  on any search pattern. What the rules do not settle is listed for him.

## How code is written and committed

- Test first, and see each test fail (use an empty stub where a test would
  otherwise fail only for want of the module).
- Write and change files with the file tools only: no shell here-documents
  for file edits.
- **The hook is the check** (the owner, 12 Dec 2026, session 3). The pre-commit
  hook runs the research tests (which of them: "Added on 23 Dec 2026") and
  refuses a commit on any failure or error. Never bypass it (no `--no-verify`). No second run by hand just
  before a commit. When any run fails, show the FAILED lines with the last
  line before running anything again; the hook prints them last. The hook
  is in the main folder's `.git/hooks`, on this PC only: it runs for every
  working copy of the repository here, and it is not part of a commit.
- Commit after each step or decision. No Claude attribution.
- Nothing per account is published. No path that names a folder on one
  computer in a committed file. The tags `research/phase-0-archive` and
  `research/phase-1-archive` are never pushed.

## How to report

- Plain English, bottom line first, numbers grounded in data.
- NZ time, read from the clock or from `git log`. **Read the clock before
  writing any time** (times were written ahead of it on 4, 5 and 7 Dec).
- Before stopping at the end of a session, bring `HANDOFF.md`, `LOG.md` and
  `CHANGELOG.md` fully up to date, with one starter prompt for the next
  session, or with what comes next in place of the prompt (project decision,
  23 Dec 2026). A new `HANDOFF.md` replaces the old one: the old one is not
  copied into the archive (the owner, 11 Dec 2026). Git keeps every version.

## Added on 7 Dec 2026

- **A dry run must count exactly what the run will fetch.** One counted only
  the filing lists an event needed (13) while the fetch took every older list
  of a company (55). Count with the same function that fetches.
- **Every ruling on what an event is cites a filing and a sentence.** A
  vendor's record (Alpaca's typed list, or how it writes a rate) may sort the
  work; it rules nothing.
- **Say whose list a count used.** A count of what Phase 0's correction
  touches was made on the lab's lists and reported as Phase 0's panels; Phase
  0's own lists are shorter.
- **A fix to the inputs of `WS00-H2016` is an implementation fix**, recorded
  under it before the run, with what it touches counted first.
- **A failure inside 2021-26 is a production item too**: bring it to the owner
  with what production's prices show. A production fix is his to decide, on
  its own branch.
- **A research script names its price source, and Yahoo Finance is never
  one** (added that night, after 4 fetches from Yahoo that nobody counted).
  The engine picks a source by itself, and with nothing set and no key it
  picks Yahoo. Set `PRICE_HISTORY_SOURCE` to `alpaca` before the engine is
  asked for a bar (a pull's start-up does). The lab enforces it
  (`research/lab/price_source.py`, put in place by importing `research.lab`):
  in a research run, asking for bars with no source named is an error, never
  a fallback. A script that only reads stored bars reads the store
  (`engine.cache.get_price_history(ticker, "alpaca", ...)`) and never calls
  `ensure_cached` or `get_history_df` with a span that runs past the stored
  days: those fetch.
- **A script that should make no call runs inside `pull.no_network()`.** If
  it is not a pull, it has no business on the network, and this makes that
  true instead of assumed.
- **A figure carried into a check names its result file and commit** (added
  that evening). A check was held to "233 rows" that had been right for 27
  minutes: a ruling changed the table it was measured on, and nobody measured
  again. When a ruling changes a table, every figure measured on it before is
  out of date until it is measured again.

## Added on 8 Dec 2026

- **A figure goes into a file only after the run that produces it, copied
  from its output.** A hand-over's test count was written before the run it
  named. It matched; that is luck, not a measurement.
- **No time is written ahead of the clock, and a test checks it.**
  `tests/research/test_lab_clock_check.py` fails if any time written today in
  `LOG.md`, `CHANGELOG.md`, `HANDOFF.md`, `archive/HANDOFF-archive.md` or the
  registry is later than the clock. It is part of the research tests, which run before
  each commit. In a workstream's own `HANDOFF.md` and `LOG.md` the rule holds
  by hand: the test does not read them (the owner, 22 Dec 2026).
- **The 24 Phase 0 scripts outside the price-source guard stay as they ran.**
  Any one of them run again in Phase 1 gets the import line (`research.lab`)
  then, and comes off the list in `tests/research/test_lab_script_scan.py`.
- **When a test fails, write down its name before running anything again**
  (added that evening). A research test failed once at 4:37pm and passed four
  minutes later; nobody had its name, so what failed is a guess.
- **What is brought to the owner, and what is recorded without asking** (added
  that night, his words): "an item that touches no member month in the test
  window, or moves no member hold by more than 1%, is recorded as a known
  limit without asking me. Bring me only what is above that line." The size
  is read from price levels, never from a return. A workstream records its
  known limits in its findings report, under "Data" (the owner, 22 Dec 2026).
- **A pull needs its count shown to the owner and his go, unless his ruling names
  the count** (added that night). A rule of his that needs calls does not
  carry the calls with it.
- **Wherever a spin-off's terms and a close are cited and checked, the
  engine's factor is used, whatever the gap** (added that night). A gap is
  a reason to check the terms and the close, not a threshold.

## Added on 10 Dec 2026

- **The `WS00-H2016` run refuses an unclean working copy and writes its
  commit into its result.** The commit stage 1 runs from is tagged locally,
  `research/ws00-h2016-run`. That tag is never pushed.
- **Stage 2 of `WS00-H2016` runs in the background, and nothing in the
  working copy is touched until its result file is written.**
- **Added that night.** The tag of the commit stage 1 runs from is
  `research/ws00-h2016-run-2`. `research/ws00-h2016-run` stays on `1c8cc0b`,
  the record of the first attempt, whose stage 2 stopped with an error
  before any result. Neither is ever pushed.
- **A smoke run of a script in stages runs one stage a command**, each a
  process of its own, sharing only the files the real stages share. A smoke
  that runs two stages in one process lets the second find what the first
  left in memory, and proves less than it looks to.

## Added on 11 Dec 2026: the archives, and how much is read

- **Where the older records are.** `LOG.md` and `CHANGELOG.md` hold the
  entries from 10 Dec 2026 on. Everything dated before that is in
  `archive/LOG-archive.md` and `archive/CHANGELOG-archive.md`; the hand-overs
  up to 10 Dec 2026 are in `archive/HANDOFF-archive.md` (the three were moved
  into `research/archive/` later on 11 Dec 2026). The settled blocks of
  `WS00-H2016` (its registration, every ruling, the records of both stages)
  are in `registry/ws-00-archive.yaml`; its result, its corrections list and
  a pointer stay in `registry/ws-00.yaml`, where the lock reads the result.
  Moved word for word on 11 Dec 2026; nothing was deleted
  (`research/workstreams/phase-1/housekeeping_archive.py`). An archive is a
  record of what was written then: it is not added to and not reworded.
- **Read the last entry of a long file with a search or a tail, not the
  whole file.** Find the last `## ` heading, then read from there.
- **Read no file over 500 lines whole unless the step needs it.** Search it,
  then read the part.
- **Scripts and test runs print summaries, not tables.** The rows go into
  the result file; the screen gets the counts.
- **Use a subagent for a broad search across many files.** It brings back
  the conclusion with the file and line, not the files.
- **Every real dividend is taken out of the adjusted series exactly once,
  whatever doubled it** (the owner, 11 Dec 2026), by the materiality rule.
- **Data clean-up for Phase 1 stops after the fixes of 11 Dec and (b), (d)
  and (e)** (his word). Anything found later goes through the materiality
  rule during Phase 2: above the line it is brought to him, below it it is
  recorded as a known limit.

## Added on 12 Dec 2026: what a workstream session needs that was missing

The owner approved the refreshed workstream prompt that day (`PROGRAM.md` Section
11.2) and asked that every standing rule be here and not in the prompt.
Every rule above holds for a workstream session as written, except the line
on records, which this section replaces for it.

- **Where a workstream works.** A workstream session works in its own git worktree,
  on branch `research/ws-XX-<name>`, started from `main` after the Phase 1
  merge, in the main folder's `.claude/worktrees/`. It writes only inside the paths `PROGRAM.md` Section 9 lists, the
  one list of them (the owner, 14 Dec 2026).
  **It does not push before the lead has checked the finished branch** and
  added its last commit. Then "Who pushes", above, holds for it. The owner
  decides the merge.
- **A workstream's own records.** "How to report" asks for `HANDOFF.md`,
  `LOG.md` and `CHANGELOG.md` to be brought up to date: that is the lead's.
  A workstream keeps `research/workstreams/ws_XX/HANDOFF.md` and
  `research/workstreams/ws_XX/LOG.md` (an underscore since 14 Dec 2026, so
  the folder imports), reads its own HANDOFF after
  `research/HANDOFF.md`, and brings both up to date before it stops. It
  writes nothing to `research/LOG.md`: the lead adds one line there.
- **What the lead adds to a workstream's work** (the owner, 23 Dec 2026): its line
  in `research/LOG.md`, and its literature notes moved to
  `research/literature/`. They go on the workstream's branch as the last
  commit before its pull request, after the lead has checked that the branch
  touches only its own paths. So the check comes first and is made on the
  workstream's own commits, and one pull request holds it all.
- **The hook is the check, for a workstream too** (the owner, 12 Dec 2026,
  session 3). The pre-commit hook runs the research tests at
  every commit, in the working copy being committed, and refuses the commit
  on any failure or error. Never bypass it (no `--no-verify`), and make no
  second run by hand just before a commit. Read the line the hook prints:
  the last line of pytest, which says how many passed (for example "1,726
  passed, 3 skipped"). When any run fails, a commit's or one made by hand,
  show the lines that start FAILED with the last line before running
  anything again. One commit a command. (Six commits were made in one
  command with their tests on 12 Dec 2026.)
- **One person, two names.** `PROGRAM.md` calls the owner "Delta".

## Added on 13 Dec 2026: how a session is run

The owner's answers to the usage check, in his words (report 01b is kept in the
archive tag).

*For a workstream (the owner, 14 Dec 2026, his ruling 6.12 on report 01a):*
this section holds for a workstream session too, except that a workstream
reads its own `HANDOFF.md` and `LOG.md` at the start, and reads its own
statistics from the harness.

- **One piece of work a session.** A session writes its hand-over at each
  natural stop and stops. When the owner says the context is past about 400,000
  tokens, finish the current step, write the hand-over and stop.
- **The starter reading is `RULES.md`, `HANDOFF.md` and the last entry of
  `LOG.md`.** The changelog is not read at the start: `HANDOFF.md` must
  stand on its own. A changelog entry is read only when the hand-over names
  it for a step, by searching for that one heading.
- **A changelog entry says what was done, why, any ruling in the owner's words,
  and each figure with its file.** About half the length of the entries of
  12 Dec. Every ruling and figure stays. The hand-over is written once, at
  the end.
- **A file over 500 lines is read in parts.** A large output that Claude
  Code saves to a file is searched, never read whole. A command that reads
  a result file prints only the fields the step needs.
- **Subagents, by model.** Searching files, finding where something is,
  summarising a long file or test output: haiku or sonnet. Mechanical edits
  to an exact spec, boilerplate tests, running scripts and reporting
  counts: sonnet. Building lab code to a plan: opus. Rulings, statistics,
  design, review of a subagent's work, audits: the lead. The lead checks
  what a subagent hands back before it is used.

## Added on 14 Dec 2026: his rulings on the audit (report 01a)

*For a workstream (the owner, 20 Dec 2026, his ruling 4 on report 01c):* this
section holds for a workstream session too. What it asks of the lead is the
lead's.

- **`WinError 1450` at collection means the PC ran short of memory, not
  that a test is broken** (the owner, 14 Dec 2026, H1). The hook runs four test
  workers since that day. A run that stops at collection with `OSError:
  [WinError 1450]`, an `ImportError` and "Different tests were collected"
  failed for want of memory. Show its FAILED and ERROR lines with the last
  line, as for any failure; then wait until no other test run or heavy
  script is going, and commit again. Nothing is changed for it.
- **An exception to "every ruling on what an event is cites a filing and a
  sentence" (7 Dec), his word, 14 Dec 2026 (2.1):** two tables,
  `dividends_of_another_company.csv` and `dividends_listed_twice.csv`, are
  ruled from the vendor's lists and his rulings, since their values were
  checked. Each row names the result file that read it. No other table is
  excepted.
- **The hook's time line is five minutes with one session working and seven
  with two** (the owner, 22 Dec 2026, his second word that day; it was three from
  13 Dec; put here on his ruling 1.7 of 14 Dec, since a hand-over is replaced
  each session). The hook runs four workers to stay under it (H1). **A
  session runs nothing of its own beside a commit** (the same word): it waits
  for the hook to finish. A time over the line with
  another program busy on the PC is noted in the log and not brought to him.
  Any other time over it: the lead brings it to him; a workstream notes it
  in its own log and tells the lead.
- **Any script that asks the engine for bars runs inside
  `pull.no_network()`** (the owner, 14 Dec 2026, 3.3). The engine can write notes
  into the cache table and can try to fetch (P1-C3's run of 7 Dec left 808
  rows in the scratch database).
- **A number check for a Phase 2 report names the exact path of each
  figure** in its result file (the owner, 14 Dec 2026, 5.3). Phase 1's check
  passes a figure if any value on a path holding every hint rounds to it;
  Phase 2's own checks do not.
- **Where a workstream writes is the one list in `PROGRAM.md` Section 9**
  (the owner, 14 Dec 2026, 6.5): `research/lab/features/ws_XX/`,
  `research/workstreams/ws_XX/` (with its `HANDOFF.md` and `LOG.md`),
  `research/registry/ws_XX.yaml`, `research/findings/ws_XX.md`,
  `tests/research/ws_XX/`, and a request in `research/requests/`.
- **Before a workstream's branch is merged, the lead checks it changes
  nothing outside Section 9's list; the lead's registry files and
  `research/lab/` above all** (the owner, 14 Dec 2026, his word on session B1's
  first reading). A change to a lead's registry file is accepted only when
  it came from `main`. The lead's own last commit comes after this check
  ("What the lead adds to a workstream's work", above).

## Added on 22 Dec 2026: his rulings on the delta check (report 01c)

His rulings of 20 Dec 2026, unless a line says otherwise. They hold for
every session, the workstreams' above all.

- **How a workstream's script is run**: from its worktree's top, as a module:
  `python -m research.workstreams.ws_XX.<script>`. Run by its path it cannot
  import the lab. (Phase 1's scripts each carry lines of their own for that.)
- **"A workstream does not pull data: it writes a request in
  research/requests/ and the lead pulls, so the pull rules hold with several
  workstreams at once."** The rules above on pulls are the lead's. What a
  request holds is in `PROGRAM.md` Section 9.
- **"A literature note goes in the workstream's own folder, and the lead
  moves it to research/literature/ at its merge."**
- **"A red team reproduces a number from the report and the committed code; a
  run again only on the lead's word."**
- **"On a stamp the session stops; the second index is not run until I
  rule."** A stamp is the harness's "suspect". The lead's word that clears it
  is a `clears_<date>` line in `phase-1.yaml` to `phase-4.yaml`.
- **How the lead's word reaches a workstream** (a run again, a clearance): the
  lead writes it on a branch of its own, it reaches `main` by pull request,
  and the workstream merges `main` into its branch.
- **At most two workstream sessions run at once.**
- **No session of the research program uses the Supabase connector or
  plugin**, even where one is offered.

## Added on 23 Dec 2026: his rulings on WS-06's 18 places

- **In a research session this file wins over `CLAUDE.md` and over what the
  Claude app asks for**, where they differ. So a session commits after each
  step, on its own branch, though `CLAUDE.md` says to commit only when the owner
  asks; and no commit or pull request carries a Claude line, though the app
  asks for one.
- **"A workstream writes every feature so that a higher value is the one
  predicted to do better. In a workstream's file the registry check refuses
  any predicted sign but +1."**
- **"An entry close to a row already seen is allowed only if its definition
  was committed before that row was seen. Otherwise it comes to me."**
- **What Tier A means** is in `PROGRAM.md` Section 6.4, in his words: a clear
  or likely predictor in Chen and Zimmermann's list. The entry's reference
  quotes the idea's name there; one that is not on the list is tier B.
- **"Low-risk features are judged on plain returns. A known limit, stated in
  the findings report."**
- **"The lab gives features two ready-made tables, each held to its hash: SIC
  codes, and SPY's closes. They need no request."** How to ask for them, and
  everything else a feature is handed, is the table in the `evaluate-factor`
  skill. SPY's closes are the total-return ones: its dividends are in them.
- **"No French factors in features."**
- **"A workstream may register a batch in one commit, build the features in
  one or a few, then run them one at a time."** Each run's files are still
  committed before the next run.
- **The hook's short set is in force** (his word that afternoon). A commit of
  nothing but run files, recorded results or notes runs the registry check,
  the scans, the clock and the words: about half a minute. **Any code change
  runs every research test, and so does the commit that holds a hand-over**,
  which is a session's last: a session does not end on any other.
  `research/lab/hook_set.py` decides, says why on the screen, and runs
  everything in any doubt. `RESEARCH_HOOK=all` asks for everything. The hook's
  text is `research/lab/pre-commit.sh`; a branch without the first file runs
  everything.
- **A baseline's rule names the pin's fields** (`run/pinned_engine_tree`,
  `run/on_pinned_engine`) where the pin has moved since the file it is held
  to. The baseline of 23 Dec is accepted as it stands (his word).
- **For the lead, before the next harness check is run**: the registry check
  is made to open its reports and hold the entry to them, as it does for a
  workstream's. A test fails when one is registered, and says what to build
  (`tests/research/test_lab_registry.py`).
- **A PDF**: the page reader saves the file and cannot read it. Take the text
  out with `pdftotext` (it comes with Git, in Git Bash), and read the page
  itself where a table's rows come out of line.

## How a tier is read off the list (project decisions, 23 Dec 2026)

They settle places 1 to 3 of WS-06's seven new ones. The list is Chen and
Zimmermann's Open Source Asset Pricing: `SignalDoc.csv` in their repository.
`PROGRAM.md` Section 6.4 says what Tier A means and is not changed.

- **The list's rating of the exact definition decides the tier.** A definition
  the list has under its own name and rates neither clear nor likely is tier B,
  whatever a close relative is rated. WS06-LOWIVOL is the example.
- **Another window than the list's keeps the tier only if a paper uses that
  window, and the entry cites it.** WS06-LOWVOL is the example: a year of days
  is Novy-Marx's (2016).
- **Where the list's words and its code differ, the code decides.** So a tier
  is checked against the code, not the table alone.
- **"A yearly definition read on the last twelve months, by the day they became
  public, keeps the list's rating: the formula and the span are the same, and
  only how soon it is read differs. A version on one quarter's flow is another
  definition. Each entry says this."** (Project decision, 24 Dec 2026, from
  WS-02's hand-over.)
- **NOA and INVCH are WS-02's and not WS-07's** (project decision, 24 Dec 2026):
  net operating assets, and the change in inventory. WS-07 leaves both off its
  list.

## Added on 24 Dec 2026: the combination entry (project decisions, 23 and 24 Dec 2026)

- **Each new workstream registers one more entry, `WSXX-ALL`, in the same
  commit as its others and before any of them runs**: the equal-weight average
  of all their ranks. Tier B, one test, a blank adds nothing. How it is
  written and run is in the `evaluate-factor` skill; the registry check holds it
  to its first commit. WS-06 has none, and never gets one.
- **"Enough values" means at least 20 names with a value in at least half of
  the window's months, in both indexes.** A script shows it for every member
  and for the combination before the first entry runs
  (`research/lab/enough_values.py`). A member that fails is taken out by a dated
  line before the first run; after it, none is taken out for any reason.
- **The average is rounded to 12 decimals before it is ranked**, so that equal
  totals reached by different members share a rank.

## Added on 24 Dec 2026: the hook's two new rules (project decision)

- **"The short set runs a findings report's own tests when the report or its
  words change."** They are `tests/research/ws_XX/test_findings.py`. They run on
  a short commit of any of that workstream's files, since the report copies from
  its notes, its results and its registry entries.
- **"A closed workstream's tests run only when its own files, the lab, the
  engine, the shared test files or the requirements change; GitHub still runs
  everything."** The list of closed workstreams is `CLOSED` in
  `research/lab/hook_set.py`: the lead adds one there when its findings report is
  on `main`. A commit that holds a hand-over leaves them out in the same way.
  `RESEARCH_HOOK=all` and a merge being finished run them too.

## Added on 24 Dec 2026: the filed figures, after their review (project decisions)

- **The tables of filed figures have six standing checks**, and a table made again
  passes them all before it is used: `filed_check_two_ways`, `_engine`,
  `_filings`, `_no_lookahead`, `_extremes` and, since the review, `_right_company`
  in `research/workstreams/phase_2/`. The last holds whose filings a name is
  handed to sources the lab's lists were not made from; the first five cannot see it.
- **A change to the lists of earlier companies, or to
  `filed_for_rulings.csv`, is a change to these tables.**

## Added on 24 Dec 2026: what WS-06's close left

- **The red team writes `research/reviews/ws_XX_review.md` and, for its scripts
  and results, `research/reviews/ws_XX/`** (`PROGRAM.md` Section 9). They come on
  the workstream's branch, and the lead's check before a merge allows them.
- **A feature built from counts takes the difference of the counts first and
  divides after.** Two names with the same count must get the same number: divided
  first, WS06-STEADY's did not (its review, issue 2).

## Added on 25 Dec 2026: entries recorded before a return is put right

- **"Recorded entries stand, and nothing is run again now."** (The owner, 25 Dec
  2026, ruling 5 on the market caps; in force before any price is changed.) What
  follows is his too: "after the last fix, the bound is made again with the
  confirmed events only. If a verdict could still change, it comes to me. If
  anything is then run again for this reason, all 21 entries of WS-06 and WS-02
  are, once each in both indexes, whatever they showed, with the old reports kept.
  It is a correction of data and not a new test."
- The bound is `research/workstreams/phase_2/market_caps_ic_bound.py`.
- **No entry runs before the returns are put right and the control table is made
  again** (the owner, 25 Dec 2026).
