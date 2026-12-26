# Research hand-over: the returns are put right (part B, first half); the second half, with the seventh build, waits for two things on `main`; and what a workstream starts from

**No workstream starts before the returns are put right** (the owner, 25 Dec 2026). WS-01 waits for that, and does not start on the sixth build.

Brought up to date 26 Dec 2026, from 8:34pm NZ (from the clock), by the lead, on branch
`lead/returns`. The next section is where the work stands. The standing rules are `research/RULES.md`; the
protocol is `research/PROGRAM.md` Section 6. Where this note and the registry,
`LOG.md` or `CHANGELOG.md` disagree, they win.

## The returns: part B's first half is done; the second waits

**In one line**: 54 days of 41 keys now give what a holder had, nothing else moved over 3,256,220 key days, six events stay out by name, and the seventh build, the control table, the bound and the baseline are still to come.
**The branch is not pushed**: ruling X's second half is not carried out (`RULES.md`, "Who pushes"). It does not merge `main` before both things below are there.

**The fixes are checked** (26 Dec 2026, from 10:48pm NZ, from the clock, by a separate session on branch `lead/returns-review`, started from `dff0b92`; not pushed). The report is
`research/reports/02d-returns-review.md`; its scripts and results are in `research/reviews/returns/`.

- **The 54 days hold**: every term and day read again from the filings, every first close, the lab's output against the reviewer's own arithmetic, and "before" made again
  from the tree of `1748656`. None of 40 unread reports read is a missed hand-out. So ruling CC's calls no longer wait for the check.
- **Two faults want a ruling before the seventh build**, since it reads the share counts' splits and the control table reads momentum:
  1. The checks hold the lab to its own tables. A wrong day, ratio or close written into them passes all of them (6 of 14 planted faults). `own_terms.csv` and
     `results/own_closes.json` are a second reading that a standing check could use.
  2. Aimco (ruling BB): the shares of the two dividends are in the returns and not in momentum's closes or the share count; the reverse splits are in all three. About 11
     member months of momentum are 3 points low, and 2 member months of share count 3.1% low.
- **Report 02d has three claims to correct** (the review's fault 3): "the other 11 are cash", Visteon's $43.41 against $43.40, and what the checks cannot see.
- **In the data folder**: 40 filings in `raw/edgar_phase1/filings_read/returns_review/`, a folder of the review's own, so the count of whole filings beside it is still 30.
  Nothing else there was changed. The review's 45 SEC tries are spent at 40; the other 5 are not carried over.
- **The scratch files** `returns_part_b_before.parquet` and `_after.parquet` are proved to be what their names say; they are no longer needed by a review.

- What was put right, day by day, what stays out, the checks and the holds: `research/reports/02d-returns.md`, Part B. Part A of it, and its results (`returns_*_run1.json`), are as they were.
- **The list of what was ruled in**: `phase_2/returns_b_ruled.csv`, 54 rows. What each filing says: `returns_b_said.csv`; what goes in and why not: `returns_b_decided.csv`; the terms: `returns_b_terms.csv`; the closes: `results/returns_b_first_closes.json`.
- **Where the fixes live**: 24 rows added to `phase-1/spin_offs_in_no_list.csv`; 18 added to `phase-1/split_list_fixes.csv` and Trane's changed; and a new table, `phase_2/days_as_ruled.csv`, 17 single days, read by `research/lab/days_as_ruled.py` through the price door (`prices.ruled_day_changes`).
- Calls: 30 at SEC and 26 at Alpaca, each after its dry run. SEC's 30 are used up (ruling Z), so another call there needs a new word.
- Working files in the data folder's scratch: `returns_part_a_carried.parquet`, made again after the fixes (**delete it after any change to a price**), and `returns_part_b_before.parquet` and `_after.parquet`, the two sides of the comparison. Keep both until the review: the first cannot
  be made again from today's tables.

### Rulings Q to CC on report 02d, word for word (the owner, 26 Dec 2026, evening)

> Q. The confirmed events go in: hand-outs with the engine's factor as ruled on 8 Dec, and stock dividends as splits, in the prices and in the share counts. Where Alpaca lists a stock dividend's multiplier as dollars, that row comes out. Tootsie Roll's $1.03 of 2020 to 2025, and the ten that touch nothing, are known limits.
> R. The likely ones: go for the SEC filings after a dry run, up to 25 calls, Trane's among them. An event goes in only if a filing gives its terms and its day. Any other stays out and is named. Then go for the first closes at Alpaca after a dry run, up to 30 calls with the second answers, between noon and midnight NZ. Over either limit, stop.
> S. HR, WTW and CHRD: the dividend the company paid is taken out once, and nothing else. The company's own filing shows the amount.
> T. TT: the ruling of 8 Dec is replaced if the filing gives the whole rate. If not, it stands.
> U. Large cash dividends: where the lab's day is over a holder's by more than 1 point, the day gets the holder's return: the close plus the dividend, over the close before. That is VC, MLI, DPS, KDP, GEN and AIV, and HR if it still qualifies. Below 1 point is a known limit.
> V. Of the 16 spin-offs at Alpaca's own amount: Kellogg, MDU and W. P. Carey are measured on the files on disk, and put right only if they are over 1 point off. The 13 from June 2024 on go on the Phase 3 list, to be settled before the lockbox is opened.
> W. The 969 unread reports are a known limit. The review of this work reads a sample.
> X. Part B is in two halves. The first is the calls, the fixes and the checks on the prices, then stop. The seventh build, the control table, the bound and the baseline wait until the lab has its own copy of the stock lists and the engine pin has moved, on main. This branch does not merge main before that.
> Y. CLAUDE.md is brought in line with the new rule on who pushes, in a commit of its own.
> Z. Ruling R's limit at SEC is 30 calls. That covers HR's filing, one with Aimco's final amount, and any second try.
> AA. Charter, BellRing and Aimco of February 2019 go in at what a holder of one old share received, in the same form as ruling U: what the holder has at the close, in new shares and cash, over the close before. Charter's share counts are put on the new basis from that day. Aimco goes in only on a final amount from a filing. If none gives it, it stays out and is named.
> BB. For Aimco in February 2019 and November 2020, check whether a reverse split came with the dividend, and whether the lab carries it. The two are put right together, or not at all.

And, with Z to BB: "The pull's own check of a first close is run on the 14 closes already on disk too. One that fails is read, never let through."

After the first half was done (recorded from 8:46pm NZ, from the clock):

> CC. A later session makes at most 3 calls at SEC (Pfizer, Starwood, Occidental) and 3 at Alpaca (Orion again, and the first closes of WK Kellogg and Net Lease Office), after a dry run of each.
> Pfizer, Starwood and Occidental go in only if a filing gives both the terms and the first day without the hand-out. A fall in the price does not settle the day.
> Realty Income goes in if Alpaca's second answer and a later copy of SEC's list both give ONL to Orion; an out-of-date copy then does not count.
> Kellogg and W. P. Carey follow ruling V once measured.
> Whatever fails stays out as a known limit, by name, with no further calls. GameStop and Park stay out.
> These calls wait until the fixes have been checked by a separate session.

On the review of the fixes (recorded 27 Dec 2026, from 9:51am NZ, from the clock, before any is carried out). The letters DD are skipped, since they are a ticker:

> EE. Fault 1: the review's own_terms.csv and own_closes.json become a standing second reading. A test holds every ruled term, day and close to it, and holds momentum's day and the share count on each ruled day to what its kind of event should do. The review's files are not edited. An event added later gets its own second reading, in a new file, made from the filing by a subagent that is not shown the first reading.
> FF. Fault 2: for Aimco in February 2019, the shares paid and the reverse split cancel, so neither shows in momentum's closes or in the share count. The cash part still shows in momentum, as every cash dividend does. The day's return does not change. November 2020 is a known limit, by name, with its size. This settles ruling BB.
> GG. A day stands where a filing gives the day of completion without the hour, the next trading day is the vendor's day, and the close fell on it. The eight days in the review stand on that. Where the three disagree, the event stays out. For Pfizer and Starwood this replaces ruling CC's sentence on the day; Occidental still needs its terms from a filing.
> HH. Fault 3 is corrected in report 02d by a dated note, with the old words kept. Mueller's debentures are named as general knowledge, not read in a filing, and its day stands. Fault 4 is noted. The unread reports stay a known limit, with the review's figures.

**Q to V, Y, Z, AA and BB are carried out, and so is the first half of X.** W is a known limit; its sample is for the review. **CC is not carried out: no call of it is made.**

**The second half waits for two things, both on `main`: the lab's own copy of the stock lists, and the moved engine pin** (ruling X). Then, on this branch:

1. Merge `main`. Then run `returns_b_every_key save` under a new name and hold it to `returns_part_b_after`: nothing but what `main` brought may differ.
2. **The seventh build of the universe table, once** (rulings J, O, P and Q; "If the universe table is made again", below, has the steps). It reads the share counts' splits, so beside those rulings' rows it moves the market caps of CBSH, TR, MDC, CHTR and DWDP: the row-by-row
   comparison has to allow them by name, and the lab's split-adjusted closes it reads changed on 43 days.
3. The control table, once. Its momentum changes in 143 member months of the S&P 500 and 231 of the S&P 400 (`returns_b_holds.json`).
4. The bound, once, with the confirmed events only (ruling 5). If a verdict could still change it goes to the owner.
5. The baseline, its rule committed first. This branch changes prices it reads, so equality is not the rule: the days of `returns_b_ruled.csv` are what may move it.
6. The records, the search of every commit, the push and one pull request.

**What comes first: a separate session checks the fixes. Then a later session carries out ruling CC**, before the seventh build, which is made after the last fix (ruling J). What it starts from (report 02d, B.3):

- **SEC, at most 3**: Pfizer's report of 16 Nov 2020 (0001193125-20-294847), Starwood's of 12 May 2016 (0001104659-16-120268) and Occidental's of 27 Jul 2020 (0001140361-20-016673). `returns_b_filings.py` stops at 30, ruling Z's limit, and all 30 are used: the 3 need their own count.
- **Alpaca, at most 3**: Orion (ONL) again, and the first closes of WK Kellogg (KLG, 2 Oct 2023) and Net Lease Office (NLOP, 2 Nov 2023). Noon to midnight NZ.
- **The later copies of SEC's list are on disk**: from January to March 2022 all six give ONL to Orion alone.

**What the second half should know:**

- `phase-1/check_report_numbers.py` counts 48 and 26 rows in the two older tables, as report 01 says. They now hold 66 and 50, so those lines of it fail. Report 01 is a record of its day: the check is run on the tables of before 26 Dec 2026, or not at all.
- The pull of the filings moves the manifest out of the data folder into the working copy, so the main folder shows `filings_read/MANIFEST.json` as deleted until this branch is merged. Nothing is lost: the file is in this branch.
- **PG&E**: the cover less 477,743,590 is the exact count; the balance sheet ruling J names is 1.4% under it in Jul to Sep 2023 alone. **Permian**: its blank months could take 771,752,591 for Feb to Apr 2024 (report 02d, Section 7).

## The market caps: done, and what they leave for the returns session

**In one line**: the sixth build of the universe table is in use since 26 Dec 2026; it passes its four checks; 76 member months in it are known to be wrong or out of date, and the seventh build puts them right.
Its pull request is merged (26 Dec 2026). **A branch that has not merged `main` since refuses the new table, by its hash.**

- What was measured, ruled, done and found: `research/reports/02c-market-caps.md`. The review: `research/reviews/market_caps_review.md`; its files are not edited.
- Every ruling, step and result, as this file held them: `research/archive/market-caps-handoff.md`, word for word.
- The old tables are beside the new one in the data folder, as `_build1` to `_build5`. The record of the hashes is `phase_2/results/feature_tables.json`; the one before is `feature_tables_run1.json`.
- The 2021-26 baseline after all of it: 2,904 of 2,905 values equal, the other being the commit's name (`market_caps_baseline_compare.json`).
- In the lab's returns the key UAA reads class A's closes since 25 Dec. Ruling 5 (`RULES.md`, "Added on 25 Dec 2026") holds for that.

### Rulings I to L and N, word for word (the owner, 26 Dec 2026), for the returns session

> I. The sixth build goes in use as it stands. The 76 months are a known limit, by name and month. The average check lists them under their own heading, "known to be wrong, for the seventh build", and never as read and right. It passes only while nothing else is left, and it must fail if one of them is still wrong after the seventh build.
> J. The seventh build is made once, in the returns session, after its last fix. For it:
>    - CPAY, GXO and JBHT: the same report's balance sheet count, for the months listed;
>    - PCG: the balance sheet's count, for every month whose cover counts the extra shares, once a filing says what they are. The dry run for that filing goes to the returns session;
>    - RGA, PR and AA: blank in the months listed;
>    - CZR: left as it is. The count was right for its day.
> K. The earnings test added to ruling F stands.
> L. After the table is in use, measure and change nothing: for every member month on a cover count, compare it with the same report's own balance sheet count, on the files on disk. Commit the method first. Give how many months differ by over 5%, 10% and 25%, in all and in the test window. List each name over 10% with its months and both counts, and say which looks right where the filings on disk show it. Under 10% is a known limit. This list goes to the returns session for rulings before the seventh build. It does not stop this branch.

> N. Permian's 8 months on the cover count stay let through for this branch, marked "not confirmed in a filing". They go on ruling L's list for the returns session, with the filing that would settle them.

### Rulings O and P on ruling L's list, word for word (the owner, 26 Dec 2026, evening), for the seventh build

> O. GNW and DLTR: the same report's balance sheet count, for the months listed. GRMN: a known limit, since it is under 10% once the thousands are taken out. GME and RGEN: left as they are, a known limit until a later report is on disk.
> P. Permian's 8 months: the cover stands if the three reports show that it counts both classes. If not, they are blank.

### The eight names of ruling J

By month and count in `phase_2/market_caps_known_wrong.csv`, which the check beside the quarter's average reads.

| Name | Months wrong | In the test window | What the table uses | What the filings on disk say | Off by |
|---|---|---|---|---|---|
| CPAY (FleetCor) | Nov 2018 to Feb 2019: 4 | 4 | 122,850,784, the cover | That is the shares issued. The same report's balance sheet: 88,648,486 outstanding | +39% |
| GXO | May to Jul 2023: 3 | 3 | 181,072,412, the cover | The same report's balance sheet: 118,889,000. The covers before and after: 118.8 and 118.9 million | +52% |
| JBHT | Feb to Apr 2021: 3 | 3 | 83,657,096, the cover | The same report's balance sheet: 105,653,644. The covers before and after: 105.7 million | -21% |
| RGA | May to Jul 2020: 3 | 3 | 79,137,758, the balance sheet | That is the shares issued, filed with no treasury shares. The report before has 16,481,656 of them, so 62,656,102 | +26% |
| PCG (PG&E) | Oct 2022 to Nov 2026: 50, of which the check sees 5 | 19 | the cover, 2.47 to 2.68 billion | Each cover since Jul 2021 is 477.7 million over the same report's balance sheet (506 million once). What those shares are is in no filing read here | +22 to +25% |
| PR (Permian) | Feb to Apr of 2024, 2025 and 2026: 9 | 3 | 540,789,758 in 2024, the balance sheet | The covers before and after give 566.0 and 769.9 million. Likely class A alone against both classes; not read in a filing | -30% in 2024 |
| AA (Alcoa) | Aug to Oct 2024: 3, of which the check sees 1 | 0 | 179,559,688, of 29 Apr 2024 | From before the deal reported on 1 Aug 2024 (item 2.01). It had no S-4, so ruling 1 does not reach it. 258,360,908 on 31 Dec 2024 | -31% |
| CZR | 30 Oct 2020: 1 | 1 | 160,833,608, of 31 Jul 2020 | Right for its day. The next cover, of 30 Oct, is 208,277,138: shares were sold in between | -23% |

If PG&E's filing says otherwise than ruling J expects, that file's rows change by a ruling.

### Ruling L's list: ruled by O and P, above, on 26 Dec 2026

Of 108,651 member months on a cover count 69,812 can be compared with the same report's balance sheet: 1,720 are over 5% apart, 1,251 over 10% and 576 over 25% (1,372, 1,004 and 491 in the test window). **The whole
list, 436 reports of 128 names with both counts, is `phase_2/market_caps_cover_list.csv`** (a name in both indexes is counted in each). The cover looks right in 1,153 months, the balance sheet in 93, and 5 cannot be said yet. Of the 93, 60 are ruling J's
(CPAY, GXO, JBHT, PCG). These were left, and rulings O and P settle them:

| Name | Months | In the test window | The cover | The balance sheet | What the figures say |
|---|---|---|---|---|---|
| GNW (Genworth) | Aug to Oct 2020: 3 | 3 | 594,010,907 | 506,000,000 | The balance sheet looks right: the cover is the shares issued. +17% |
| DLTR (Dollar Tree) | Mar to May 2016: 3 | 3 | 205,759,864 | 234,968,078 | The balance sheet looks right: the covers beside it and the next average are 235 to 236 million. -12% |
| GRMN (Garmin) | Jan 2016 to Jun 2019: 27, of which 23 have a market cap | 27 | 208,077,418, later 198,077,418 | 187.5 to 190.3 million, filed in thousands | The balance sheet looks right: the cover is the shares issued. +4% to +10% with the thousands out. 10 more months to Jan 2020 use the same covers |
| GME (GameStop) | Sep to Nov 2026: 3 | 0 | 504,500,990 | 449,100,000 | Cannot be said yet: nothing later is on disk |
| RGEN (Repligen) | Oct and Nov 2026: 2 | 0 | 63,923,738 | 56,692,755 | Cannot be said yet. A completed deal was reported between the two days |
| PR (Permian), ruling N | Sep and Oct 2023, May to Oct 2024: 8 | 2 | 565,955,410; 769,949,894; 802,536,888 | None in these reports | Not confirmed in a filing |

**Permian is settled** (26 Dec 2026, evening): the covers of its three reports, 10-Q of 3 Aug 2023 (0001658566-23-000079), of 8 May 2024 (0001658566-24-000053) and of 7 Aug 2024 (0001658566-24-000080), each count
both classes. By ruling P the cover stands in all 8 months. **So is PG&E**: the extra shares are the company's own, held by a subsidiary and by the utility. "Looks right" is from the figures filed and not from a filing's text. The reports of the other five are in report 02c, Section B.4.

### If the universe table is made again

- To a new file, by `phase-1/build_universe.py` (about 8 minutes). Then the row-by-row comparison (`market_caps_table_changes.py`) and the four checks (`market_caps_checks.py rebuild|average|close|filings <ending>`), all passing before it is used.
- Then the renames, held to their hashes, and `feature_tables_record.py`, its earlier result renamed first. Its rule names the sixth build's counts (720 and 6), so it needs a ruling for the seventh.
- Then `market_caps_table_facts.py`, its earlier result renamed first: tests hold the README, the skill and the limit a report prints to it.

## The filed figures: done

The tables of filed figures were made again on 24 Dec 2026 after their review and are on `main`. Their decisions and checks, as this file held them: `research/archive/filed-figures-handoff.md`, word for word. The
results: `research/reports/02b-filed-figures.md`. The rules in words: `research/plans/filed-figures-design.md` and `filed-figures-items.md`. Three things from there still hold:
- A table made again passes its six standing checks first (`RULES.md`), and that file says how to run them on this PC.
- **The second reader's author must stay blind**: whoever extends it has not opened the lab's code for the rules, and is told which files are barred.
- **Worktree `.claude/worktrees/filed-figures-review` holds data that git does not.** Do not remove or clean it without the owner's word.

## Gate 1, and the workstreams closed so far

**GATE 1 PASSED on 22 Dec 2026.** His words (registry `phase-1.yaml`,
`gate_1`):

> Gate 1 passes. The Factor Lab gives back the stored validation and the Phase
> 0 baseline, and refuses the lookahead, the lockbox and a second run. P1-G7
> failed and stays failed on the record; the noise bar, checked by G8, G9 and
> G10, is its remedy. The site's score is not shown to predict returns in
> either period. The known limits stand as listed. Section 6 is frozen. Phase 2
> starts with one workstream, WS-06, alone: no second one starts until its
> first entry has run on both indexes and I have seen it.

**WS-06 is closed** (24 Dec 2026). Its 13 price signals each ran once in both
indexes and none is shown. Its findings report, `research/findings/ws_06.md`, its
review, `research/reviews/ws_06_review.md`, and all its files are on `main`.
**"Not shown" is a weak word there.** From each entry's own spread, months and bars,
at a true IC of 0.03 the five Tier A entries clear theirs 14% to 36% of the time and
the eight Tier B entries 4% to 16%; at 0.05 it is 35% to 81% and 17% to 69% (the
review, issue 1; the program's middle figures are in
`research/reports/02a-what-the-bars-miss.md`).

**WS-02, quality, is closed** (25 Dec 2026). Its seven signals and their combination each ran
once in both indexes, and none is shown. Its section is the last one here. **No next workstream
is named yet**: each starts on the owner's word.

Phase 1 is one commit on `main`. The commits of Phase 1 that the records name
by their short hash are on the lead's PC only, under a local tag that is never
pushed: do not look for them. From Phase 2 on, every commit is on `main`.

## Where you start

1. Your prompt is `research/PROGRAM.md` Section 11.2, with your number and
   name filled in. It lists what you read. Read it in parts, by heading.
2. Your worktree and branch, from the main folder, off GitHub's `main`:

   ```
   git fetch origin
   git worktree add .claude/worktrees/ws-XX-<name> -b research/ws-XX-<name> origin/main --no-track
   ```

3. **The data is in the main folder only.** Your worktree has the manifests
   and no data. In every shell that runs a lab script, set
   `RESEARCH_DATA_ROOT` to the main folder's `research/data`. A missing folder
   or file is an error, never an empty answer.
4. The libraries: `requirements.txt`, `requirements-dev.txt` and
   `research/requirements.txt`.
5. Your folders do not exist yet; you make them. They are the ones Section 9
   lists: `research/lab/features/ws_XX/`, `research/workstreams/ws_XX/`,
   `research/registry/ws_XX.yaml`, `research/findings/ws_XX.md`,
   `tests/research/ws_XX/`, and a request in `research/requests/`. Write
   nowhere else. When a piece of work is finished, the lead has checked it and
   added its last commit, its session may push its own branch and open its pull
   request (`RULES.md`, "Who pushes"). The owner decides the merge, which is made
   with a merge commit. Every commit on your branch becomes public that
   way (`RULES.md`, "Where the work happens", says what none may hold).
6. At most two workstream sessions run at once, and each starts on the owner's
   word.

## What you start from

- **Not a score that works.** The site's score is "not shown in 2016-2021" in
  both indexes (`WS00-H2016`), and on 2021 to 2026 it points the right way
  but does not clear its bar (S&P 500 +0.0275, t 1.81; S&P 400 +0.0203, t
  1.49). No factor is promoted. "Already-promoted features" is none.
- **A tool that is hard to fool.** One call evaluates one feature, with every
  metric of Section 6.2, from its registry entry or not at all.
- **The months.** January 2016 to May 2024: 70 months of discovery and 31 of
  validation in each index. The lockbox, June 2024 on, is refused.
- **The literature report** of your area, `research/literature/ws-XX-*.md`,
  and `methods.md`.
- **The program's count of tests stands at 62**: 41 of WS-00's, WS-06's 13 and
  WS-02's 8. Each entry you register adds to it, the failures included.

**`WS00-H2016` has run: no re-run and no variation of any kind.** The S&P
400's sector-neutral figure (t -2.06) gets no follow-up. `P1-KNOWN-NULL`, `-2`,
`-3` and `-4` are not run again. No gate is run again. SPY's closes, the Kenneth
French factors and State Street's file are downloaded: nothing of them is
pulled again.

## How a new feature is run

The order of work is the `evaluate-factor` skill
(`.claude/skills/evaluate-factor/SKILL.md`). In short:

1. **Register and commit** the entry in `research/registry/ws_XX.yaml`:
   definition, prior evidence, predicted sign (always +1: a higher value is
   the one predicted to do better), tier, noise seed in your range, status
   "pre-registered". The harness refuses an entry whose tier, sign or seed was
   changed after its first commit. A batch may be registered in one commit and
   its features built in one or a few; the entries are then run one at a time.
   **In that same commit goes `WSXX-ALL`, the combination of them all**, and before
   the first entry runs a script shows that each gives enough values (the skill,
   "The combination entry"; the steps in order are in WS-02's section, below).
2. **Build the feature, test first.** It reads only the view it is handed, cut
   off at its day. The skill has one table of everything that is, and is not.
   SIC codes, SPY's closes, company numbers by the day each became public, and
   market caps are ready made and need no request. Other new data comes in as a table with a "date" column, the day it became public,
   read through `view.table`.
3. **Run the S&P 500, commit its files, then run the S&P 400, commit its
   files.** The run's settings come from
   `research.lab.run_settings.for_index(index)` and are handed on unchanged.
   The first reading in a process takes about 14 seconds.
4. **The harness writes the files itself**, into your `results/` folder: a
   record before the first return is read
   (`<ENTRY-ID>_<index>_record1.json`), then the noise features' t values
   (`<ENTRY-ID>_<index>_noise1.json`, about 230 KB), then the report
   (`<ENTRY-ID>_<index>.json` and `.md`). Commit all four.
5. **A run counts from its record.** One that stops partway has been used:
   commit its record and tell the lead. A second run is refused.
6. **Record the result in the entry in the report's own words, in quotes**
   (the S&P 400's clause holds a colon).

**A worked example**: WS06-REV1M, run on 23 Dec 2026 by the skill to the letter.
Its entry is in `registry/ws_06.yaml`, its feature
`research/lab/features/ws_06/rev1m.py`, its run script
`research/workstreams/ws_06/rev1m_run.py`, its test
`tests/research/ws_06/test_rev1m.py`, and its six files in
`research/workstreams/ws_06/results/`. Its runs took about 6 and a half minutes
in the S&P 500 and 5 and a half in the S&P 400.

What stops you, and what to do:

| What the harness says | What it means |
|---|---|
| The working copy is not clean | Commit the last run's files. Never delete, stash or clean them |
| `TooFewValues` | No month has 20 names with a value and two different values among them. No run was used |
| "Not the lab's own: ..." | A setting was changed by hand. Hand on what `for_index` makes |
| "no headline t" in the report | The report is whole. The reason is in `no_headline_t`; the FDR step's p is 1 |
| `Lookahead` | The feature asked for something dated after its day. An error to fix, never to catch |
| A name refused for any reason but "no price file" | The run stops. Bring it to the lead |
| `Locked` | The lockbox, or a freeze passed by hand. Do not work around it |
| A report stamped "suspect" (a mean IC of 0.10 or more) | Treat it as a bug. Commit the files, write "suspect: with the lead", and STOP. The other index is not run until the owner rules |

**How the lead's word reaches you** (a run again, a stamp cleared): the lead
writes a dated line in `phase-1.yaml` to `phase-4.yaml`, it reaches `main` by
pull request, and you merge `main` into your branch. After a stamp is cleared the entry goes back to
"pre-registered" with the result "not run in the sp400; the sp500 run, stamped
and cleared".

**Data you do not have**: you do not pull. Write a request in
`research/requests/` (its README says how) and tell the owner.

**The hook is the check.** It runs in your worktree at each commit and refuses
the commit on a failure. Since 23 Dec 2026 a commit of nothing but run files,
recorded results or notes runs a short set, in about 40 seconds, with your findings
report's own tests once you have them (`tests/research/ws_XX/test_findings.py`). **Since 25 Dec
2026 a red team's result files are run files too**: a `.json` or `.md` added to
`research/reviews/ws_XX/results/`. Any code there runs everything, and so does a result file that is
changed, renamed or deleted, in either folder. Any code
change runs every research test, and so does the commit that holds a hand-over,
your session's last. "Every" leaves out the closed WS-06's tests where nothing they
read has changed. The hook says which it ran, and why. Everything takes three and a half to a little over
four minutes since 25 Dec 2026, WS-02's tests in it and one session working: 211 seconds at `8192cfd`, 225 when it
was timed, 250 at `81a9721`, each 4,308 passed, 3 skipped. The line is five minutes
with one session and seven with two; a time over it goes in your log, and you tell the
lead. Run nothing of your own beside a commit.

## The scans that read your code

They read source only, at every commit (`tests/research/test_lab_rule_scan.py`
and `test_lab_script_scan.py`), and they over-count on purpose. A false alarm
is never an exemption: rename your code, or bring it to the lead. They fail:

- a feature module that opens a file, or reaches the lab by any way but
  `research.lab.features`;
- a feature that reaches behind the view;
- a result written any way but `research.lab.results.write_new`;
- a script with neither the scratch start nor `pull.no_network()`, a dry run
  that could reach the network, or one that asks the engine for bars outside
  `no_network()`;
- a setting passed by hand;
- any file under `research/workstreams/` that names the freeze.

Run a script from your worktree's top as a module: `python -m
research.workstreams.ws_XX.<script>`.

## Known limits that stand

If your result leans on one of these, say so in your findings report, under
"Data". The longer list is report 01, Section 7.

**The data**

- A sector is today's label applied to the past (registry WS00-L1). The
  controls are scored on it, and they stand (his word, 14 Dec).
- **The industry codes' dates.** A SIC code is today's too, applied to the past: no
  free dated source was found, so how many names changed industry in the window is not
  known, and ten codes against EDGAR were not checked (project decision, 24 Dec 2026).
- The incremental row is measured on the names that have all four controls:
  about seven name-months in ten in the S&P 500 (99 of the 101 months), three
  in four in the S&P 400. Each report prints both counts.
- **The four controls keep the skipped quarter.** The engine's "twelve months"
  misses the fourth quarter on about 84% of name-dates. So a value or quality
  entry can look new only because it repairs that flaw. Every findings report on
  one says so beside its incremental row, as well as under "Data".
- Six S&P 500 names have no price file: GOOG, NWS, FOX, DISCK, UA and ACE. A
  report lists them as refused for "no price file".
- Before January 2021 the check that a ticker's prices are one company's is
  weaker (Section 6.5).
- **The lab's LIST of dividend events is matched by symbol.** It lacks what a
  renamed company paid under its earlier ticker; for BNY, COR, DOC and CADE it
  holds another company's rows, and it still holds what Alpaca gives for
  MAC's day. Nothing the harness reads uses it. A dividend feature must not,
  for these keys.
- Alpaca's dividend list misses some special dividends, and the adjusted
  series follows it (Cracker Barrel 2016 to 2019; Ford in early 2016).
- CADE's own dividend of 14 December 2021 (0.20 a share, 0.69% of the close)
  is not in the series.
- The rule for a dividend listed at another amount than the filing's is used
  for one day only (MAC's, 21 April 2020).
- BFH's 12 S&P 400 rows whose momentum looks back over 8 November 2021 are not
  re-scored in the baseline measurement.
- The Kenneth French Data Library revises past values. An exposure in a report
  is to the factors as downloaded on 8 December 2026 NZ (CRSP vintage 202609).
  The files end on 30 September 2026: a lockbox run whose holds run past that
  is refused until a newer download, a new named pull.
- SPY, 20 March 2026: Alpaca's series takes out 1.8226 a unit where State
  Street's record says 1.796999 (2.56 cents, 0.003875% of the price). His
  ruling. SPY's distribution of 18 December 2015 is before the first bar (4
  January 2016), so no hold spans it.
- SunPower, 18 November 2026, "not settled" in `split_list_rulings.csv`: a
  known limit, settled only if it ever touches a member month.
- Visa's ruling cell in `share_class_rulings.csv` keeps its old words, with a
  dated note that the code uses the company's own as-converted total.
- **The filed figures** (the owner, 24 Dec 2026; sizes in report 02b, Sections 5, 6 and 7):
  - a figure a year before can be another business's after a merger in which the other side counts as the
    buyer. For the five names known (JCI, KNX, CHFC, HR, COLB) it still stands in 47 of 57 member months;
    CBS and Viacom in 2020 is a milder form. An entry on a change over a year gives the coverage of `before`;
  - `may_be_zero` rests on lists of tags that are not complete: a line filed under a tag outside them can
    still be read as zero. Tags that fewer than five companies filed were not read;
  - JCI, CB, KNX, AVGO and ARRS are blank in 15 member months of 2015 to 2017, where the right company's
    facts are not on disk. The universe table and the controls keep the company they had there;
  - DISCK has no filings and no price file;
  - an item is what the company tagged, not a definition;
  - a report can give a figure a thousand or a million times too large or too small, and
    nothing blanks it: 0.16% of member months at most in any item, where it can be shown.
    An entry that uses a change in the filed share count says in its registered definition
    what size of change it treats as blank;
  - a new holding company's own small balance sheet is handed over until its first report
    after a merger (WestRock, Amcor, Linde);
  - a wrong sign stays in a line that can be below zero (debt due in a year, depreciation);
  - twelve months put together from pieces are held to a second version of their earlier
    part, and often there is none: for up to 3.5% of member months (debt_raised, S&P 500).
    Nor is the year held to its own parts;
  - transition reports (10-KT, 10-QT) are not read: 0.1% of member months or less (the market caps' share counts do read them);
  - gross profit is thinner in 2016 to 2018. An entry that uses it gives its coverage by
    year;
  - a bank's revenue is before its interest cost. An entry that uses revenue says what it
    does with banks.
- **The market caps** (the owner, 25 and 26 Dec 2026; the longer list is in `research/lab/README.md`, "Limits of version 1"; report 02c):
  - 76 member months of CPAY, GXO, JBHT, RGA, PCG, PR, AA and CZR are known to be wrong or out of date, 36 in the test window,
    until the seventh build;
  - a cover's count under 10% from its own report's balance sheet is not looked at, and 38,839 member months on a cover
    have no balance sheet count to set beside it;
  - Pinnacle's January and February 2026 stand on a count from before its deal, whose S-4 was not seen;
  - issue 9 of the review: a split's factor is not exact (71 member months, by at most 0.017%);
  - issue 10: a count filed on the as-of day is used even if it came after the close (1,210 member months);
  - issue 11: a cover's count can be copied from a year before (Cardinal Health, one quarter, 1% to 2%), which one source
    cannot show.

- **The returns** (the owner, 26 Dec 2026; report 02d, Sections B.2 to B.4):
  - six events stay out: Pfizer (17 Nov 2020, 5.4%), Starwood (13 May 2016, about 7.6%), Realty Income (15 Nov 2021, about 2.3%) and
    Occidental's warrants (3 Aug 2020, about 3.8%) cross member holds; GameStop's warrants and Park's dividend of 2017 cross none to May 2024;
  - the ten that touch nothing (report 02d, Section 2), the other keys HLS and OAS, and FBHS, which lacks its later key's MasterBrand row;
  - Tootsie Roll's $1.03 of 2020 to 2025 stands as cash, and its share counts of those years carry no 3%;
  - a large cash dividend that puts the day under 1 point from a holder's is left as Alpaca carries it (Healthcare Realty and Chord among them);
  - Kellogg, MDU (0.9 points) and W. P. Carey in 2023 stay at Alpaca's own amount. The first and the last cannot be measured on the files on disk;
  - momentum reads closes with no dividend in them, so it still sees the fall of a large cash dividend (Dr Pepper Snapple, -82%);
  - 969 reports of a completed deal beside a small fall are not read (ruling W: the review of this work reads a sample), and about one
    hand-out in sixteen could still be missed.

**What the lab cannot see** (his ruling 1 of 20 Dec: "What takes a deliberate
trick is a known limit; the red team and the lockbox hold against that")

- Of report 01c: 1.4 and 2.3 (apart from 2d), 1.5 (apart from 2j), 1.9, 1.10,
  1.11, 1.13, and a module's setting assigned by hand.
- Four that each need a deliberate act: a run's record deleted before any
  commit together with its report; git's reflog expired or a run's commit
  removed from it; a report edited by hand before it is first committed; a
  report written by hand and committed with fields that match its entry.
- The look-ahead alarm does not see a small leak (an IC of 0.03, say).

**Phase 1's own scripts**

- A gate script run again stops partway and can write no record. No code
  refuses it as a whole; gates are never run again.
- Scripts that ran once, are records, and would now be refused:
  `run_settings_check.py`, `fresh_worktree_check.py`, the three known-null run
  scripts, `audit2/part1_b_runs.py`, and the delta check's probes of 1.2, 1.3,
  2.1 and 2.2 (F03, R13, D13, T13, D12, D10, W10 and V14 among them). The
  reports of `P1-KNOWN-NULL` and `-2` were named before the one-report rule.
- P1-C1 would not pass on today's door, by design of the fixes of 8 to 12 Dec.
  A comparison of your figure with Phase 0's panels differs on those names.
- The 808 rows of 7 Dec in the scratch database's cache table stay (P1-C3).
  The lab's door does not read them.
- `WS00-H2016`'s entry reads differently from the commit that first added it
  (its `predicted_sign` words moved to `ws-00-archive.yaml` on 11 Dec).
  `registered` refuses it first for its status.

## Things that bit Phase 1

- **"Refused" proves nothing unless a control gets through.** Test the honest
  version beside the one that must be refused.
- **A test that matches one common word cannot fail.** Match the refusal's own
  part, then take the rule out in a scratch process and see the test fail.
- **A figure goes into a file after the run that gives it, copied from its
  output.** Slips on 8 Dec and again on 22 Dec 2026.
- **YAML reads a leading zero as octal**, and a result with a second colon
  outside quotes breaks the whole file.
- **A commit command that shows only its last lines hides the hook's line.**
  Search the output for "passed".
- **A shell that moves into a folder stays there.** Start each command from
  your worktree's top.
- **`WinError 1450` at collection means the PC ran short of memory**, not that
  a test is broken (`RULES.md`).
- **When a test fails, write down its name before running anything again.**
- **A subagent's hand-back is a claim, not a finding.** Check it before use.
- **Files are changed with the file tools only**: no shell here-documents and
  no `sed -i`.

## For the lead

### The lead's open list

**First, before any workstream: the returns, in a session of their own** (the owner, 25 Dec 2026): DWDP, the ten
candidates (YUM, CTXS, PNR, ASH, SNX, XPO, ZD, VYX, ENOV, WYN), KAR and TNL. Ruling 5 holds for it (`RULES.md`, "Added on 25 Dec 2026"). Its three points, word for word from ruling 4 on the market caps:

> - DWDP gets DD's two rulings. Check every ruling on prices for other
>   keys of the same company that lack it;
> - the 10 SEC calls are approved. First closes at Alpaca wait for a
>   dry run and a go;
> - search wider for events the series lacks, down to 1% of the price:
>   the spin-off tags in SEC's facts on disk, item 2.01 on the full
>   filing lists, and SEC's quarterly form indexes for Form 10-12B, as a
>   dry run first.

**Part A and part B's first half are done** (26 Dec 2026): "The returns", at the top. **The second half makes the universe table's seventh build**, once, after its last fix. "The market caps", at the top, has what it needs: ruling J, month by
month, for the eight names, and rulings O and P. PG&E's and Permian's filings are read.

- **The control table is made once by that session, after its last fix, and no entry runs before then** (the owner, 25 Dec 2026, ruling C).
  `panels/phase1/control_table.parquet` still holds the momentum of UAA made on its old closes.

Then what WS-02's close left (25 Dec 2026). None of them holds up its pull request.

1. **The watchlist's one written rule**, put to every entry of every workstream. It is not
   written. It is due before the end of the program, and nothing is put on the watchlist before it.
2. **WS02-DGPA's "yes" is read together with its side.** In the S&P 400 its report says
   `clears_both_at_5_percent: true`, and that is on the side that was not predicted (mean rank IC
   -0.0230, t -2.32). The field is the size of the t alone. Whatever reads the reports, for the FDR step
   or for Phase 3, reads `on_the_predicted_side` with it. A dated note beside the entry says so.
3. **The hashes of the lab's tables, written into each result made from them.** The tables are
   not in git, so a result that names only its commit does not say which tables it was made on (the
   review of WS-02, issue 9: `features_match_*.json` and `enough_values_*.json`).
4. **WS-02 is in `CLOSED`** (`research/lab/hook_set.py`) since 25 Dec 2026. Its tests import a file of WS-06's and
   two of `phase_2`'s, so a change there runs them too (`READS_TOO`).

### Standing notes

**Before the next harness check is run**, the registry check is made to open its
reports (the owner, 23 Dec 2026). A test in `tests/research/test_lab_registry.py`
fails when one is registered, and says what to build.

**The hook** is `research/lab/pre-commit.sh`, copied as `git show` gives it to
the main folder's `.git/hooks/pre-commit`; the one before it is beside it, as
`pre-commit.before-24-dec-2026`. A change to the file is not in force until it
is copied again, on the owner's word. The change of 24 Dec 2026, in the comment alone, was
copied that day at 12:34pm NZ. Which tests are run is `research/lab/hook_set.py`, which the hook
reads from the branch it runs in. A workstream that closes is added to `CLOSED` there.

**Its time, before and after 25 Dec 2026** (`phase_2/results/hook_times_*.json`; no other test run was on the PC):

| Run | Tests | Seconds | Seconds of work, over four workers |
|---|---|---|---|
| Before, three runs | 3,712 | 308.5, 277.5, 295.7 | 1,051, 1,009, 896 |
| After, two runs, turn about with the last two | 3,759 | 217.9, 195.6 | 725, 648 |
| After, with WS-02's tests in it, one run | 4,311 | 227.2 | 774 |

- **Nothing was measured with two sessions working.** The work is 28% less, so those runs should fall in step, and nobody has seen it.
- **The PC's own speed moves the times.** Under a long load its processor slowed from over twice its base speed to about 80% of it,
  and files nobody had changed took up to 70% longer (read off the screen that day, in no result file). Compare two commits turn about, never one now and one an hour ago.
- **Where the time goes now** (774 seconds of work): 25% `test_lab_harness_registry.py`, 17% WS-02's tests, 13%
  `test_lab_registry.py`, 5% `test_lab_registry_combination.py`, 3% WS-06's.
- **What is left is mostly git.** The registry check asks git four questions for each report. One test, the check of the program's
  own registry, takes 16 seconds with 42 reports, is in the short set too, and grows with every workstream. If the time comes back,
  asking git once for a file's reports is the place to start.
- To time it again: `python -m research.workstreams.phase_2.hook_times <name>`, with nothing beside it.

**How the tests share what they set up** (25 Dec 2026). A made-up run that many tests read is made once in a process
(`_the_run`, `test_lab_harness_registry.py`), a small repository once (`tests/research/kept.py`), a made-up name of WS-06's once
(`ws_06/made_up.py`). Each test gets a copy of its own. **A test that changes the lab, or the registry first, makes its own run
with `harness.evaluate`**; `_the_run` refuses it. That the tests still catch what they are for was shown with 79 planted faults
(`phase_2/hook_faults.py`, `results/hook_faults_1.json` and `_2.json`).

**When the lab's code changes**, the baseline is run and compared the same way:
`research/workstreams/phase_2/baseline_names_rerun.py` and
`baseline_names_compare.py` are the pattern: its rule names the pin's fields, and
it passed on 23 Dec 2026. The baseline does not call the harness. For a change to
`engine/`, the pattern is `baseline_engine_words_rerun.py` and its compare.

**The latest baseline is `market_caps_...`**, on today's pin, at `197e9c9`
(`baseline_market_caps_rerun.py` and its compare, `market_caps_baseline_compare.json`: 2,904 of 2,905 values equal to
the one before, `faster_hook_...`, the other being the commit's name). Hold the next one to it.

**An unfinished merge** (the owner, 25 Dec 2026: "the registry check must not read an unfinished merge as a finished one").
Merge `main` in one step, whatever conflicts: the way round of 24 Dec 2026, in two steps, is not needed any more. When a merge stops at
a conflict the hook runs before the merge is a commit, and `HEAD` has nothing of what the merge brings. So where `HEAD` does not
hold a thing, the check now asks the commit being merged in:
- a report counts as committed where it is staged, and on disk, exactly as that commit has it. One changed on the way, staged or
  not, is refused, and so is one the other branch changed after it was added;
- a combination entry is held to its first commit there. Until then a bad one a merge brought was let through without a word;
- a lead's clearance a merge brings is read, by the check alone. A run still refuses it, and still needs a clean working copy.

Met for real that day: with WS-02 being merged in, the old check found 16 problems, one for each of its reports, and the new one
none. **A merge with no conflict runs no test on this PC**: git does
not call the pre-commit hook for it. GitHub's run on the pull request is its check. `git merge --no-commit --no-ff`
and then `git commit` runs the hook on it.

**The pin moved on 23 Dec 2026**, on the owner's word, to `975364f`: only the
engine's comments changed, and the baseline gave the same figures. A branch made
before it is off the pin until it merges `main`; its reports would say so.

**The owner's name** stays in 12 files, 61 times, and no more is to be taken out
(`RULES.md`, "Where the work happens", says which and why).

**A run again** (his choice A, 14 Dec) and **a stamp cleared** (22 Dec) are
blocks in a lead's file. `phase-2.yaml` does not exist yet: make it
with the first of them, on a branch of the lead's own. It reaches `main` by
pull request, which is the owner's to merge.

```
runs_again_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
clears_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      report: research/workstreams/ws_06/results/WS06-MOM_sp500.json
```

Each `runs_again` line allows one more run. The earlier report is renamed
(`_run1`, the `.json` and the `.md`) and committed first. After a run that
stopped partway, the line names its record.

**When a change to `engine/` reaches `main`** (his word, 22 Dec 2026): the lab
is then off its pinned engine, and every report would say so. The lead runs
the 2021-26 baseline and compares it with the saved one, value by value, and
the pin (`research/lab/engine_pin.py`) moves only on the owner's word. No
workstream moves it. The pattern is of 22 Dec, in
`research/workstreams/phase-1/audit2/`: `gate1_baseline_rerun.py` (from a
fresh worktree), `gate1_baseline_compare.py`, and `engine_change_reach.py` with
`engine_change_reach_links.py`, which say whether the lab reaches what changed.
Each writes a new result file and never over an old one.

**At a workstream's merge**: before its branch is pushed, check that it
changes nothing outside Section 9's list, `research/lab/` and the lead's
registry files above all, but for its red team's own path
(`research/reviews/ws_XX_review.md` and `research/reviews/ws_XX/`), and that none of its commits or commit messages
holds what `RULES.md` keeps out of them. Then add the lead's own part: one
line in `LOG.md`, and its literature notes moved to `research/literature/`.
It goes on the workstream's branch as the last commit before its pull request,
after the lead has checked that the branch touches only its own paths (his
ruling, 23 Dec). Then the branch is finished, and its session may push its own branch
and open its pull request (`RULES.md`, "Who pushes"). The owner decides the merge.

**The lists**: Phase 4 holds 20 items (`registry/ws-00.yaml`, `phase_4_list`),
Phase 3 holds 5 (`phase_3_list`: the one lockbox run needs a code change
first; the 13 spin-offs of ruling V, by name, are settled before the lockbox is opened).

**When the scheduled jobs run, NZ time** (daylight time, UTC+13; on the
24-hour clock). A push to `main` starts none of them and disturbs none under
way.

| Job | When (NZ) |
|---|---|
| Creator scan | every day 01:00, 07:00, 13:00, 19:00 |
| Bots, before the US open | Tue to Sat 01:30 |
| Bots, the daily run | Mon to Fri 10:45 |
| Warm caches | Tue to Sat 10:30 |
| Leaderboards | Sun 02:10 (S&P 400), Mon 02:10 (S&P 500) |
| Snapshot | Mon and Thu 04:30 |
| Validation | the 1st 17:00 and the 2nd 05:00 |

A clear time to push: 14:00 to 18:30 NZ, any day but the 1st of a month.

## Tests

- After `main` was merged into the branch (22 Dec 2026): the whole suite,
  4,341 tests, 4,323 passed, 18 skipped. The skipped: 15 want a Postgres
  address (`TEST_POSTGRES_URL`), 3 want `bash`, which PowerShell lacks. Gate
  1's runs added 17 research tests, so 4,358 are collected.
- **The whole suite runs on six workers, not eight.** On eight, one web page
  test passed its own limit of 30 s.
- The number check of report 01
  (`research/workstreams/phase-1/check_report_numbers.py`): 239 checks, 0
  failed.
- **GitHub runs the whole suite on Linux**, on every pull request and on every
  push to `main` (`.github/workflows/tests.yml`; item 17 of the Phase 4 list,
  built early). It installs the newest versions the requirements files allow,
  so it can fail on a package's new version when nothing here changed (item 19
  is the remedy). This PC's packages are older and are not upgraded without
  the owner's word. The hook on this PC is still the check at each commit.

## What comes next

1. The pull request of branch `lead/market-caps-review` is merged (26 Dec 2026).
   **The first half of part B of the returns is done, on branch `lead/returns`, not pushed. Next, on branches of their own: the lab's own copy of the stock lists, and the engine pin's move on the owner's word. Then the second half, with the seventh build (at the top), before any workstream.** Then the other three points of "The lead's open list", above. The faster hook's pull request and
   WS-02's are merged (25 Dec 2026).
2. **WS-06 is closed.** The lead's check of its branch and of its findings report is
   made, its pull request is merged, and the list it left for the lead is done (24 Dec
   2026). **The FDR step waits** until the program's entries are all in (project
   decision, 24 Dec 2026). Its reports were written before a blank by-sector row gave
   its reason, and before a run saved its noise t values. They stay as they are.
3. **The combination entry is built** (24 Dec 2026), with the S&P 400 report's first table,
   the noise t values and the hook's choice of tests. All of it is on `main`.
4. **Waiting for the owner's word**: which workstream is next.

## WS-02, quality: closed

**All eight entries are not shown** (25 Dec 2026). Seven signals and their combination, `WS02-ALL`, each ran once in
each index, on the tables of filed figures of 24 Dec 2026. None is promoted and none is on the watchlist. **They bring the
program's count of tests to 62.** The FDR step waits for the whole program.

| Entry | S&P 500: mean rank IC, 21 trading days (t) | S&P 400: mean rank IC |
|---|---|---|
| WS02-GPA, gross profit over assets | -0.0020 (-0.14) | -0.0083 |
| WS02-NOA, low net operating assets | +0.0142 (+1.83) | +0.0040 |
| WS02-INVCH, low growth of inventory | +0.0017 (+0.15) | +0.0049 |
| WS02-PACC, low percent operating accruals | -0.0045 (-0.42) | -0.0031 |
| WS02-ACCR, low balance sheet accruals | -0.0150 (-1.43) | -0.0053 |
| WS02-CFOA, operating cash flow over assets | +0.0178 (+1.44) | +0.0087 |
| WS02-DGPA, a year's rise in gross profit over assets | -0.0136 (-1.23) | -0.0230 |
| WS02-ALL, the combination | +0.0041 (+0.51) | -0.0064 |

- **"Not shown" is not "no effect".** Each entry by itself at 95%, in the S&P 500: a true rank IC of 0.05 is
  outside what the months are consistent with for all eight, and 0.03 for six; the size expected before the runs is
  inside for five and at the edge for three. With all eight read at once it is inside for all.
- **WS02-NOA is the nearest**: it meets every rule judged by a sign and fails the bars (1.98 and 2.25).
- **WS02-DGPA's "yes" in the S&P 400 counts against it**: see "The lead's open list", point 2.

Where things are: the report, `research/findings/ws_02.md`; the review, `research/reviews/ws_02_review.md`, whose ten
issues are each settled where `research/workstreams/ws_02/LOG.md`, part 6, says; the notes on papers,
`research/literature/ws-02-quality.md`, `ws-02-additions.md` and `ws-02-papers-reopened.md`; its own hand-over,
`research/workstreams/ws_02/HANDOFF.md`. **One comment still names the notes' old folder**, at the head of
`registry/ws_02.yaml`: the registry's words are not changed. Read `research/literature/` there.

**No entry is run again, and none is registered because of these results.**

The rest of this section is what WS-02 started from. It is kept for the next workstream that reads the filed figures.

### What a workstream can read of the filed figures

Everything below is ready made and needs no request. The run script asks for
`settings.lab_tables("filed_figures", "filed_for", "market_caps")`, and a feature reads
`filed.figures(view, "<item>")` and `filed.market_caps(view)`. The skill has all 40 items.

| Idea | Items | Member months with every input, S&P 500 / S&P 400 |
|---|---|---|
| Return on equity | net_income, equity | 97.6% / 96.4% |
| Accruals | net_income, operating_cash_flow, assets | 93.8% / 92.4% |
| Gross profit over assets | gross_profit, assets | 53.9% / 54.3%; in 2016 44.7% / 49.2%, in 2024 59.6% / 59.9% |
| Piotroski's score, this year's inputs alone | net_income, operating_cash_flow, assets, long_term_debt, current_assets, current_liabilities, gross_profit, revenue, a share count | 39.0% / 34.3% |
| Operating profitability with overheads | gross_profit, overheads | gross_profit alone 53.7% / 54.2%, overheads alone 53.2% / 47.4%; the two together are not counted |

From `workstreams/phase_2/results/filed_check_two_ways.json` (report 02b, Sections 2 and 3). Every one of them is far
above "enough values" (20 names in half of the months). Coverage is the narrower question:
a signal on half of the index is a signal about that half, banks and property left out.

**What it cannot read without a request**
- **More than one year back.** `filed.figures` gives the newest figure and the one a year
  before. Five years of margins or earnings (quality minus junk, stability, earnings
  volatility) are not handed over, and an earlier scoring day (`view.at`) reaches back to
  January 2016 and no further. The lab's table does hold figures made public from April 2009
  on, so this needs no pull: a request asks the lead to let the helper hand them over.
- **Prepaid costs, deferred revenue and accrued costs.** They are not among the 40 items,
  so the cash-based profitability of Ball and others (2016) cannot be built from its own
  parts. Operating cash flow over assets can, and is another definition.
- Invested capital has no item of its own: the definition says what it is made of.

### What is already seen

- **WS-02's eight rows**, above. An entry close to one of them goes to the owner before it is
  registered (`RULES.md`, 23 Dec).
- **The site's profitability factor is gross margin, net margin, return on equity and
  debt to equity** (`engine/screener.py`, `_score_profitability`). Its result alone has been
  read in both periods, as figures with no verdict: 2016 to 2021, S&P 500 +0.0061 (t 0.43)
  and S&P 400 -0.0134 (t -1.05) (`registry/ws-00.yaml`); 2021 to 2026, -0.0023 (t -0.20) and
  +0.0078 (t 0.72) (report 00, the baseline). So an entry on a margin or on return on equity
  is close to a row already seen: it goes to the owner before it is registered (`RULES.md`,
  23 Dec).
- **That factor is also one of the four controls**, and the controls skip the fourth quarter
  on about 84% of name-dates. An entry here can look new only because it repairs that. Its
  findings report says so beside the incremental row.

### The known limits that touch it

All are under "Known limits that stand" above, with their sizes in report 02b.

| Limit | What it asks of an entry |
|---|---|
| Gross profit is thinner in 2016 to 2018 | Give coverage by year |
| Banks and property companies have no gross profit and no current assets, and a bank's revenue is before its interest cost | The definition says what it does with them |
| Overheads are filed by about half of the companies | A blank is not a zero: a company that files none has costs elsewhere |
| A figure at another scale: 0.16% of member months at most in any item; share counts 0.13% | An entry on a change in the share count (Piotroski's) registers the size of change it treats as blank |
| Two bases with no second version: up to 5.6% of the cost_of_revenue figures put together from pieces | Known limit in the findings report |
| A line that can be below zero keeps a wrong sign (depreciation) | The same |
| net_income, equity, pretax_income, interest_expense, receivables and research_and_development come from tags that differ in meaning | An entry on the level of receivables or interest_expense gives the share from each tag (`filed.share_by_tag`) |
| A new holding company's small balance sheet before its merger | Known limit in the findings report |

**Two more from WS-06's review.** A feature built from counts, as Piotroski's is, takes the
difference of the counts first and divides after: two names with the same count must get the
same number. And a score from 0 to 9 has many equal values, so the ticker decides who is in
which fifth: read those rows with that in mind.

### The combination's steps, in order

The skill has the template and the words ("The combination entry, WSXX-ALL").

1. Settle the list. Two near copies count twice: look at how alike the entries rank the
   names, from rankings alone, before anything is registered.
2. Register every entry and `WSXX-ALL` in one commit.
3. Build every feature, and `research/lab/features/ws_XX/combined.py`.
4. Show enough values, one index a run, and commit each file. The two can run side by side,
   and take up to about seven minutes: `python -m research.lab.enough_values ws_XX sp500`,
   then `sp400`.
5. An entry that does not give enough is taken out by a dated line under `taken_out`, before
   the first run. Rename both files (`_run1`) and show the rest again.
6. Run the entries one at a time, each index's files committed before the next.
7. Run `WSXX-ALL` last. After step 6 has begun nobody leaves the list, whatever it shows.

WS-02 took all seven. Its files are the worked example of the combination.
