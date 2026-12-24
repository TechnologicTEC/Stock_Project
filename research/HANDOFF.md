# Research hand-over: the filed figures in hand, and what a workstream starts from

Written 24 Dec 2026, from 7:06pm NZ (from the clock), by the lead, on branch
`lead/filed-figures-review`. **The work on the filed figures was stopped partway, on the
owner's word. A lead session that takes it up needs the next section and nothing from any chat.**
After it comes what holds for any workstream, written at 12:25pm that day, and last the
section on WS-02, quality, brought up to date. The standing rules are `research/RULES.md`; the
protocol is `research/PROGRAM.md` Section 6. Where this note and the registry,
`LOG.md` or `CHANGELOG.md` disagree, they win.

## The filed figures: the work in hand

**Since this was written: the tables ARE renamed and remade, and the work is stopped at check 1, which
does not pass.** "Left to build" is done (`4aa7e50`), the renames are `4df5ab2`, and steps 1 to 4 of the
remake have run. Checks 2, 3 and 4 came out as the table below says. Check 6 passes, with one case recorded as read
on the owner's word (`950fd58`). Check 1 has 3 of 3,654,120 unexplained, all one figure: Papa John's (PZZA)
operating income a year before, May to July 2020. It waits for the owner's answer; nothing was changed to make
it pass. Steps 5 to 8 have not been started, and of the words only a part of report 02b. The last
entry of `LOG.md` has the figures. What follows is as it stood before.

**In one line, before that**: every rule was written and committed, the lab's side built, and no table
renamed or remade.

**The words on this branch are ahead of the tables.** The skill, `RULES.md` and the helper's text say
what the tables will do once they are made again. On today's tables the helper of this branch blanks no
year before and sees no other tag, because those rows are not in them yet. Do not push the branch before
the remake.

Where things are: worktree `.claude/worktrees/filed-figures-review`. The review is
`research/reviews/filed_figures_review.md`, and its files are not edited. The rules in words are
`research/plans/filed-figures-design.md`, rules 14 to 19, and `filed-figures-items.md`, Sections 7 and 8.

### The decisions, word for word

**On the review of the filed figures** (the owner, 24 Dec 2026):

> Work in the existing worktree of branch lead/filed-figures-review; its session is finished. Leave
> WS-02's branch alone. Write neutrally, with no names. No data is pulled, no entry is run and no new
> return is read. The review's own files are not edited.
>
> Decisions on the review. Tests first, each seen to fail, with a control beside it. Commit each rule
> before its data is read.
>
> 1. Issue 4. may_be_zero is given only for items where a company can truly have none: buybacks,
>    dividends_paid, shares_sold, debt_raised, debt_repaid, the debt items, short_term_investments,
>    minority_interest, preferred_stock, goodwill, inventory and research_and_development. For every other
>    item it is False. And where all the debt items are blank but an interest cost above zero was filed in
>    the same twelve months, none of them may be zero.
> 2. Issue 3. The figure a year before is blank where that period was filed again, by the view's day, at a
>    value over 10% from the first, measured as rule 10 measures it. It holds for balances and for twelve
>    months. A later filing never blanks an earlier day.
> 3. Issue 1. SKYD and ARRS get their own company's filings where they are on disk. JCI, CB, KNX and AVGO
>    are blank in the months listed, and JCI's market cap is blank there in market_caps too. The universe
>    table and the controls are not changed: a known limit. No pull is made.
> 4. Issue 2: right_company becomes one of the tables' standing checks, and the plant of another company
>    must now be caught. Issue 8: check 1 compares the figure a year before. Issue 6: the code stands, and
>    the words are corrected. Issue 10: DISCK is a known limit, since it has no price file. Issues 5, 7, 9,
>    11 and 12: the words, as the review asks. All eight points of Section 5 go in the skill.
> 5. Before you rename or remake any table, STOP and ask me whether the check of WS-02 has finished. It
>    reads the same files.
> 6. Then remake the tables, run every check and the baseline, and the review's own reader with these rules
>    added in a new file. Give, by item, how many member months each decision blanks. Bring me any item that
>    loses over 5% of its member months, any check that fails, and nothing smaller.
> 7. For the records: add to RULES.md the rule WS-02's hand-over gives word for word on yearly definitions,
>    and that NOA and INVCH are WS-02's and not WS-07's.
>
> Update report 02b, the design, the skill, the hand-over and the log. The hand-over says what WS-02 does
> next: merge main, run features_match, names_with_four and enough_values again with the earlier files
> renamed, and change no registered word. Commit, then give me the push command and the pull request's title
> and description. Stop.

**The four additions, on the check of WS-02** (the owner, later that day):

> Not A yet: there is more to build before the tables are remade. Commit the control's result first.
>
> The check of WS-02 has finished. Its report is research/reviews/ws_02/pre_run_check.md on branch
> research/ws-02-quality at 37e7b80, with zero_readings.py beside it. Read them with git show, and leave that
> branch as it is. No session is reading the tables.
>
> Your three readings stand. The merger cases the year-before rule can't catch are a known limit: give their
> count and name the ones known.
>
> Four additions, on the same terms: tests first, and each rule or list committed before its data is counted.
>
> 1. Its issue 1, by its second way. A figure other than zero filed under another tag for the same line leaves
>    the mark, so the blank may not be zero. Use the check's lists of tags, totals of debt included. Do the
>    same for every other item on the list of items that may be zero, so that the tables are remade once:
>    search SEC's facts by plain words, settle each tag by its meaning, and commit the lists.
> 2. AvailableForSaleSecuritiesCurrent may be read as a figure of short_term_investments, as its last tag, if
>    it passes a test: where it and MarketableSecuritiesCurrent are filed for the same day, they differ by over
>    1% in no more than 10% of cases, over at least 30 companies. If it fails, or there are too few, it only
>    leaves the mark.
> 3. Its issue 2. For a balance, the mark also counts a figure other than zero for a day up to 374 days before,
>    so that last year's balance is seen. A 52-week year and a calendar year are then treated alike.
> 4. The interest-cost rule already decided stays, since no list of tags is complete.
>
> The rule that brings me an item losing over 5% of its member months is about figures. For zeros held back,
> give the count by item and index, and bring me nothing for its size alone. In the hand-over, WS-02's next steps
> also include running the check's own comparison again on the new tables.
>
> Once these are built and committed, you have my yes: rename the old files, remake the tables, and finish as you
> were told. You need not ask again.

**The lead's three readings, which stand**:

1. **Twelve months added up from three filings.** On each day a piece is filed again, the total is added up again
   from the newest filing of every piece and held to the total first made. One piece moving over 10% is not
   enough by itself. A figure made from two others is held in the same way.
2. **Share counts are left out of the year-before rule.** The decision names balances and twelve months, and a
   count filed again is most often a split, which the lab puts in itself. How many it would have blanked is counted
   (check 1, `share count filed again`).
3. **ARRS is blank for its one month.** Its own company's filing list is on disk and its facts file is not.

### Where each one stands

The commits: `4a158e6` the first rules in words; `9011abb` those built; `d19d446` check 6's control;
`71e5b5c` the additions in words, with the search and the tag's test; and **"the closing commit"**, the one that
holds this hand-over, with the additions' build.

| Decision | State | Commit |
|---|---|---|
| 1. `may_be_zero` for 16 items; the interest cost | Built, not yet in a table | `9011abb` |
| 2. The year before filed again | Built, not yet in a table | `9011abb` |
| 3. The six names (`phase_2/filed_for_rulings.csv`); JCI's market cap | Built. The market cap is in force on this branch, since it needs no table; the months wait for the remake | `4a158e6`, `9011abb` |
| 4. Issue 2, check 6 (`filed_check_right_company.py`) | Built. Its control ran on today's tables and did as its rule says: it does not pass, names all 18 months, and sees the plant in 8 of 8 names | `9011abb`, `d19d446` |
| 4. Issue 8, the year before in check 1 | Built | `9011abb` |
| 4. Issues 6 and 9, the words | The design: done. Report 02b: **not started** | `4a158e6` |
| 4. Issues 5 and 10 | The skill: done. Report 02b: **not started** | `9011abb` |
| 4. Issue 7, and what checks 1 and 4 cannot see | In the two scripts' own text: done. Report 02b: **not started** | `9011abb` |
| 4. Issues 11 and 12 | Report 02b: **not started**. The design has the 8 and 9 months of an old company's figures | `4a158e6` |
| 4. The skill's eight points | Built. **Two of its paragraphs need the additions' words**, below | `9011abb` |
| 5. Stop and ask | Done; the yes is given, above | |
| 6. The remake, every check, the baseline, the reader, the count | **Not started.** The scripts are built, but the count needs a change first, below | `9011abb`, the closing commit |
| 7. The two records in `RULES.md` | Built | `9011abb` |
| Addition 1, the lists | Settled and built: `research/lab/filed_other_tags.py` | The rule `71e5b5c`; the lists the closing commit |
| Addition 1, in the helper, the maker and check 1 | Built | The closing commit |
| Additions 1 and 3, in the second reader (`filed_second_reader.py`) and its comparison (`filed_second_compare.py`) | Built, from the words alone. The comparison is not run | The closing commit |
| Addition 2, the tag's test | Run once. **It fails**: over 1% apart in 95 of 205 cases (46.3%), 33 companies. So it leaves the mark and gives no figure | The rule `71e5b5c`; the result the closing commit |
| Addition 3, 374 days for a balance | Built in the helper and check 1 | The closing commit |
| Addition 4, the interest-cost rule stays | Nothing to build | |
| Zeros held back are not brought for their size | In words (`filed-figures-items.md`, Sections 7 and 8). **Not in `filed_decisions_count.py`** | `71e5b5c` |
| The merger cases: their count and names | The count script gives it. Known: JCI, KNX, CHFC, HR and COLB, and SKYD (CBS and Viacom, 2020) in a milder form | `9011abb` |

### Left to build, before anything is renamed

1. **`filed_decisions_count.py`.** It was written before the additions. Change its text first, then its code, tests first:
   - `over_the_line` must bring figures and the figure a year before, and never `may be zero`;
   - a flag lost by a listed item is put down today to the interest cost alone, and any other is counted as "not put down
     to a decision". It needs rule 17 and rule 19 too. A way that works from the table: for each lost flag, look at the marks
     dated by the day; one within 365 days of the cash flow's last day is rule 17 (an old tag's would have held it back before);
     one 365 to 374 days before, for a balance, is rule 19; an interest cost with all five debt items blank is rule 14. A flag can
     be lost to more than one: give each count, and the total.
2. **The skill, in both files** (`.claude/skills/evaluate-factor/SKILL.md` and the fenced text of
   `research/plans/evaluate-factor-skill-draft.md` must be the same word for word, and the skill stays under 500 lines: it is at
   498). In "What `may_be_zero` means": nothing but zero was filed under this item's tags **or any other tag for the same line**
   (`research.lab.filed_other_tags`); a balance is looked for up to 374 days back; the lists are not complete. In "A blank is not a
   zero" the same. The tests that hold those paragraphs are in `tests/research/test_evaluate_factor_skill.py`.
3. Commit all of it. The count's rule and the comparison's are then committed before their data is read.

### The remake, in order

Set `RESEARCH_DATA_ROOT` to the main folder's `research/data` in every shell. Run from the worktree's top, as modules.

**Rename first, and commit the renames.** In the data folder, `panels/phase2/`: `filed_figures_sp500`, `filed_figures_sp400`,
`filed_for_sp500` and `filed_for_sp400` (`.parquet`), each to `_run3`. In `research/workstreams/phase_2/results/`:

| File | To |
|---|---|
| `filed_figures.json` | `_run3` |
| `filed_check_two_ways.json` | `_run3` |
| `filed_check_engine.json` | `_run3` |
| `filed_check_filings.json` | `_run3` |
| `filed_check_no_lookahead.json` | `_run2` (it has one run less) |
| `filed_check_extremes.json` | `_run2` (the same) |

Nothing else: check 6's control is already `filed_check_right_company_run1.json`. `filed_slips.json` and
`filed_table_changes.json` are counts of the earlier tables and stay. `filed_decisions_count.py` reads `filed_figures_run3.json` by
that name.

| Step | Command, `python -m research.workstreams.phase_2.` | Time | What it should show |
|---|---|---|---|
| 1 | `filed_figures_make` | 1 min 15 s before the additions | The figures' own rows unchanged: balance 761,702 and 817,151, twelve months 423,622 and 452,820, full year 183,522 and 200,891, two bases 9,171 and 10,934, below zero 1,318 and 1,209. More marks than 1,241,668 and 1,341,409, and three new kinds. No company number or ruled blank: 89 (77 and 12) and 2. No facts file: 67, and 327 (326 and ARRS). Ruled one by one: 15 and 3 |
| 2 | `filed_check_engine` (check 2), `filed_check_filings` (3), `filed_check_no_lookahead` (4), side by side | 3 min 30 s together | Check 2: 224,034 compared, none unexplained, the same counts as `_run3`. Check 3: 108 figures and 296 twelve months equal; the same 23 figures not found by code and the same 10 of 296 off on their day alone (Berkshire's 2014 year). Check 4 passes: 8,070 sets and days, more rows than 18,839,377, every planted row seen |
| 3 | `filed_check_right_company` (6) | 2 min 28 s | PASSES: 0 unread, 18 of 18 as ruled, the plant seen in 8 of 8. Among the other names STE's plant is not seen: known, and counted |
| 4 | `filed_check_two_ways` (1), alone | 7 min before; more now | PASSES: 3,654,120 compared, none different, the year before included; nothing off the page. It gives coverage of the year before, and the share counts reading 2 leaves out |
| 5 | `filed_check_extremes` (5), alone | 6 min 30 s | Not a pass or fail: read its ten against SEC's facts. WestRock's and Amcor's assets a year before may be gone; a new one that is wrong and that no rule covers is brought |
| 6 | The baseline, below | 30 s | 2,905 values, 2,904 equal, the commit's name the other |
| 7 | `filed_second_compare`, alone | Not known | PASSES: with all five choices moved, not one cell differs in either index, and no figure is dated by the lab before the reader's day |
| 8 | `filed_decisions_count` | About a minute | The member months each decision takes, by item; none "not put down to a decision"; the merger cases still standing |

Checks 1, 5 and 7 each hold several whole tables in memory. Run nothing beside them: this PC has 15 GB.

**The baseline** runs from a fresh worktree at the commit, as its own text says: `git worktree add --detach` a new folder under
`.claude/worktrees/`; from there run, by its path, this worktree's `research/workstreams/phase_2/baseline_review_rerun.py
fixes_to_12_dec_baseline_effect`; then from this worktree `python research/workstreams/phase_2/baseline_review_compare.py`. Its rule
holds it to `combination_24_dec_...`. Remove that worktree after.

**Then the words**: report 02b (issues 6, 7, 8, 9, 10, 11 and 12, rules 14 to 19, the new coverage and counts, the known limits), the
design's "Its size" and "How it would be checked", this hand-over's known limits, the log and the changelog. Then the push command and
the pull request's title and description for the owner. What is brought: a figure, or a year before, that loses over 5% of the member
months in which an item had it; a check that fails; and nothing smaller. Zeros held back: the counts alone.

### Known, and in no other file

- **To tell the owner with the results: the lists hold more than the check's own tags.** The check's are in whole. To its five items were
  added other names that the same search found and that say the same line (`ConvertibleDebtCurrent`, for one), and eight more totals of
  debt. In `filed_other_tags.py` the two are named apart, so the added ones can be taken out. Every addition can only hold a zero back.
- **The second reader's author must stay blind.** Its worth is that whoever writes it has not opened the lab's code for the rules. It was
  written by a helper told so, from the design's words. Extend it in the same way, with another helper, and tell it which files are barred:
  `filed_figures.py`, `features/filed.py`, `feature_tables.py`, the scripts of `phase_2/`, the lab's tests of them and the skill.
  `filed_other_tags.py` holds names alone and may be read.
- **Where the two readings may still part, if they do**: for the two marks made from two figures, the second reader takes only facts with no start
  day and the lab takes any fact of the tag. A fact of a balance with a start day is rare. A difference is read and brought, and neither side
  is changed to agree.
- **This worktree holds data that git does not.** `research/data/reviews/filed_figures/lab_handed_<index>.parquet` is what the helper handed on
  the old tables, kept by the red team. The count of what each decision takes cannot be made without it. Do not remove the worktree, or
  clean it, before that count.
- **Only JCI has a market cap to blank.** The universe table was looked at for all six names in the months ruled: the other five have none
  there.
- **The year before will not catch every merger case.** KNX in November 2017 and JCI in February 2017 read a quarter's end, which later filings
  seldom give again.
- **The hook is close to its line.** The five commits before the closing one took 290, 278, 293 and 311 seconds, the first with WS-02's session
  working too; 311 (`71e5b5c`) is over the line of five minutes with one session. It is to be brought to the owner.
- WS-02's check found its faults on the tables as they are now. Its counts are not expected to come back on the new ones.

### The starter prompt

> You are the lead session for the research program. Follow research/RULES.md. Read research/HANDOFF.md, its section "The filed
> figures: the work in hand" above all, and the last entry of research/LOG.md. Work in the existing worktree of branch
> lead/filed-figures-review. Do what is under "Left to build", then the remake and its checks in the order given, then the words. The yes to
> rename and remake is given there. No push.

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

**WS-02, quality, is next** (project decision, 24 Dec 2026). It is registered, built and
checked, and waits for the filed figures to be made again. If you are the session of any
other workstream, stop and ask the owner.

Phase 1 is one commit on `main`. The commits of Phase 1 that the records name
by their short hash are on the lead's PC only, under a local tag that is never
pushed: do not look for them. From Phase 2 on, every commit is on `main`.

## Where you start

1. Your prompt is `research/PROGRAM.md` Section 11.2, with your number and
   name filled in. It lists what you read. Read it in parts, by heading.
2. Your worktree and branch, from the main folder, off GitHub's `main`:

   ```
   git fetch origin
   git worktree add .claude/worktrees/ws-02-quality -b research/ws-02-quality origin/main --no-track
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
   nowhere else. Do not push: when a piece of work is finished and the lead
   has checked it, the owner pushes the branch, opens its pull request and merges
   it with a merge commit. Every commit on your branch becomes public that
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
- **The program's count of tests stands at 54**: 41 of WS-00's and WS-06's 13.
  Each entry you register adds to it, the failures included.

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
   "The combination entry"; for WS-02 the steps are in its section).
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
report's own tests once you have them (`tests/research/ws_XX/test_findings.py`). Any code
change runs every research test, and so does the commit that holds a hand-over,
your session's last. "Every" leaves out the closed WS-06's tests where nothing they
read has changed. The hook says which it ran, and why. Everything takes a little over
four minutes: 247 to 276 seconds at the five commits of 24 Dec 2026. The line is five minutes
with one session and seven with two; a time over it goes in your log, and you tell the
lead. Run nothing of your own beside a commit. At `6a90654` everything read 3,185 passed,
3 skipped, in 254 seconds.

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
- **The filed figures** (the owner, 24 Dec 2026; sizes in report 02b, Sections 5 and 6):
  - a report can give a figure a thousand or a million times too large or too small, and
    nothing blanks it: 0.16% of member months at most in any item, where it can be shown.
    An entry that uses a change in the filed share count says in its registered definition
    what size of change it treats as blank. The lab's market caps are not touched;
  - a new holding company's own small balance sheet is handed over until its first report
    after a merger (WestRock, Amcor, Linde);
  - a wrong sign stays in a line that can be below zero (debt due in a year, depreciation);
  - twelve months put together from pieces are held to a second version of their earlier
    part, and often there is none: for up to 3.5% of member months (debt_raised, S&P 500).
    Nor is the year held to its own parts;
  - transition reports (10-KT, 10-QT) are not read: 0.1% of member months or less;
  - gross profit is thinner in 2016 to 2018. An entry that uses it gives its coverage by
    year;
  - a bank's revenue is before its interest cost. An entry that uses revenue says what it
    does with banks.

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

**Before the next harness check is run**, the registry check is made to open its
reports (the owner, 23 Dec 2026). A test in `tests/research/test_lab_registry.py`
fails when one is registered, and says what to build.

**The hook** is `research/lab/pre-commit.sh`, copied as `git show` gives it to
the main folder's `.git/hooks/pre-commit`; the one before it is beside it, as
`pre-commit.before-24-dec-2026`. A change to the file is not in force until it
is copied again, on the owner's word. The change of 24 Dec 2026, in the comment alone, was
copied that day at 12:34pm NZ. Which tests are run is `research/lab/hook_set.py`, which the hook
reads from the branch it runs in. A workstream that closes is added to `CLOSED` there.
**Where the time goes** (`6a90654`, 795 seconds of work over four workers): 38% is
`test_lab_harness_registry.py`, 10% `test_lab_registry.py`, 12% WS-06's tests. So leaving
those out saves about 24 seconds at best; the one run timed without them took 249 seconds,
against 247 with them, inside the ordinary swing between runs.

**When the lab's code changes**, the baseline is run and compared the same way:
`research/workstreams/phase_2/baseline_names_rerun.py` and
`baseline_names_compare.py` are the pattern: its rule names the pin's fields, and
it passed on 23 Dec 2026. The baseline does not call the harness. For a change to
`engine/`, the pattern is `baseline_engine_words_rerun.py` and its compare.

**The latest baseline is `combination_24_dec_...`**, on today's pin, at `f114df4`
(`baseline_combination_rerun.py` and its compare; 30 seconds). Hold the next one to it.

**Merging `main` into a branch, where `main` brings a workstream's reports and the log
conflicts.** The hook then runs before the merge is a commit, and the registry check
refuses every report it brings ("has a change git has not committed"). Merge the
workstream's own last commit first, which does not touch the log, then `main`. The files
come out the same, and the hook passes on them all (done on 24 Dec 2026). Why: the check
asks `HEAD` whether a report is committed, and until the merge commit exists `HEAD` does not
have what the merge brings (`LOG.md`, 24 Dec 2026, "THE COMBINATION ENTRY"; what would settle
it is there, and waits for the owner). **A merge with no conflict runs no test on this PC**: git does
not call the pre-commit hook for it. GitHub's run on the pull request is its check.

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

**At a workstream's merge**: before the owner pushes its branch, check that it
changes nothing outside Section 9's list, `research/lab/` and the lead's
registry files above all, but for its red team's own path
(`research/reviews/ws_XX_review.md` and `research/reviews/ws_XX/`), and that none of its commits or commit messages
holds what `RULES.md` keeps out of them. Then add the lead's own part: one
line in `LOG.md`, and its literature notes moved to `research/literature/`.
It goes on the workstream's branch as the last commit before its pull request,
after the lead has checked that the branch touches only its own paths (his
ruling, 23 Dec). Then give him the push command and the pull request's title
and description.

**The lists**: Phase 4 holds 19 items (`registry/ws-00.yaml`, `phase_4_list`),
Phase 3 holds 4 (`phase_3_list`: the one lockbox run needs a code change
first).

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

1. **The filed figures are to be made again**, after their review and the check of WS-02:
   the section "The filed figures: the work in hand", at the top. What is on `main` is the
   table before that. **No entry runs on it.**
2. **WS-06 is closed.** The lead's check of its branch and of its findings report is
   made, its pull request is merged, and the list it left for the lead is done (24 Dec
   2026). **The FDR step waits** until the program's entries are all in (project
   decision, 24 Dec 2026). Its reports were written before a blank by-sector row gave
   its reason, and before a run saved its noise t values. They stay as they are.
3. **The combination entry is built** (24 Dec 2026), with the S&P 400 report's first table,
   the noise t values and the hook's choice of tests. All of it is on `main`.
4. **Then WS-02's steps**, in its section below, once the new tables are on `main`.
5. **Waiting for the owner's word**: how the registry check reads an unfinished merge.

## WS-02, quality: the next workstream

**Where it stands** (24 Dec 2026, branch `research/ws-02-quality` at `37e7b80`; its own hand-over is
`research/workstreams/ws_02/HANDOFF.md` there). Seven entries and `WS02-ALL` are registered in one commit and
built, and nothing has been through the harness. The program's count of tests is then 62. A second session checked
them before the first run: `research/reviews/ws_02/pre_run_check.md`. It found the features to be what the registry says, and one
fault that matters in the lab's `may_be_zero`, which the new tables put right.

**What it does next**, once the branch with the new tables is on `main`:
1. Merge `main` into its branch.
2. Rename the earlier result files (`_run1`) of `features_match`, `names_with_four` and `enough_values`, both indexes,
   commit that, and run the three again.
3. Run the check's own comparison again on the new tables (`research/reviews/ws_02/compare.py`, both indexes, its earlier results
   renamed), and `zero_readings.py`, which should find next to nothing left under the tags it looks for.
4. **Change no registered word.** The registry reads a zero "only where the lab says it may be", so the new tables change values
   and not definitions. A value that had a zero held back is blank.
5. Give the new coverage to the owner, WS02-NOA's and WS02-ACCR's above all, before the first entry runs.

The rest of this section is what WS-02 started from, and its figures are of the tables before the remake.

Branch `research/ws-02-quality`, worktree `.claude/worktrees/ws-02-quality`, folders
`ws_02`, seeds 2,000,001 to 2,999,999, ids `WS02-...`. Its ideas are in `PROGRAM.md`
Section 7, "WS-02: Profitability and quality"; its literature report is
`research/literature/ws-02-quality.md`, 646 lines: search it by heading.

### What it can read

Everything below is ready made and needs no request. The run script asks for
`settings.lab_tables("filed_figures", "filed_for", "market_caps")`, and a feature reads
`filed.figures(view, "<item>")` and `filed.market_caps(view)`. The skill has all 40 items.

| Idea | Items | Member months with every input, S&P 500 / S&P 400 |
|---|---|---|
| Return on equity | net_income, equity | 97.7% / 96.4% |
| Accruals | net_income, operating_cash_flow, assets | 93.8% / 92.4% |
| Gross profit over assets | gross_profit, assets | 53.9% / 54.3%; in 2016 44.9% / 49.2%, in 2024 59.6% / 59.9% |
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

### What to expect

- **The papers.** Profitability is the best supported idea, and most earnings-quality
  signals add little beside it. The Fama-French profitability factor has earned 1.7% a year
  since 2010 (t 0.89).
- **The bars.** Quality may be calmer than price signals. At a spread like the existing
  profitability factor's (0.118), Tier A's bars are cleared 63% of the time at a true IC of
  0.03 and Tier B's 28% (report 02a). At WS-06's middle spread it is 31% and 7%.
- **The tiers are not looked up yet.** The literature report does not give Chen and
  Zimmermann's ratings. They decide the tier, by the exact definition and by the code
  (`RULES.md`, "How a tier is read off the list").

### The combination's steps, in order

The skill has the template and the words ("The combination entry, WSXX-ALL").

1. Settle the list. Two near copies count twice: look at how alike the entries rank the
   names, from rankings alone, before anything is registered.
2. Register every entry and `WS02-ALL` in one commit.
3. Build every feature, and `research/lab/features/ws_02/combined.py`.
4. Show enough values, one index a run, and commit each file. The two can run side by side,
   and take up to about seven minutes: `python -m research.lab.enough_values ws_02 sp500`,
   then `sp400`.
5. An entry that does not give enough is taken out by a dated line under `taken_out`, before
   the first run. Rename both files (`_run1`) and show the rest again.
6. Run the entries one at a time, each index's files committed before the next.
7. Run `WS02-ALL` last. After step 6 has begun nobody leaves the list, whatever it shows.

Steps 1 to 4 are done; step 4 is done again on the new tables ("Where it stands", above).

### WS-02's starter prompt, for when the new tables are on `main`

> You are the session for WS-02: Profitability and quality. Follow research/RULES.md. Read research/HANDOFF.md, its section on
> WS-02 above all, and research/workstreams/ws_02/HANDOFF.md with the last entry of its LOG.md. Do the five steps under "What it
> does next" and bring me the new coverage. Run no entry before my answer. No push.
