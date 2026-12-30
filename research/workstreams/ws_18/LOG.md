# WS-18 log

## 2026-12-27 · The rulings this workstream starts from, word for word (3:26pm NZ, from the clock)

Given at the start of the design session, and recorded before anything else was read for it or written.

- F1. The search ends with three ideas: net share issuance over a year, research spending over market value, and operating cash flow to price. Each is registered once and run once in each index, with the combination entry the rules ask for.
- F2. None is added, swapped or varied. If an idea cannot be defined from a source that was read, or gives too few values, it is dropped before the first run and not replaced.
- F3. After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling.
- F4. No entry is registered or run before the returns are on main and the last tables are made. This session writes the design and stops.
- F5. This workstream is numbered 18 and uses the paths and the seed range that go with that number.

The branch is `research/ws-18-final-three`, started from `4d43c77`, the last commit of `lead/next-workstream`.

## 2026-12-27 · The design (3:26pm to 3:45pm NZ, from the clock)

**Done**
- `895dff6` the five rulings, above. The short set: 320 passed, 43.37 s.
- `649f658` `design.md`, before its review. The short set: 320 passed, 43.54 s.
- `87a252c` the design corrected after its review. The short set: 320 passed, 33.47 s.
- The commit that holds this line: the hand-over and this entry. It runs every research test. Its own pass line and time cannot be in it, and are given in the session's last message.

**Found**
- Research spending's figure is confirmed from the table itself: 0.70% a month, t 2.75. In the first paper's own years it is 0.47, t 1.38.
- All three ideas are "clear" in Chen and Zimmermann's list, table and code (commit `9f05339`): `ShareIss1Y`, `RD`, `cfp`.
- No source that was read counts a company that files no research spending as a zero. 68.6% of the S&P 500's member months and 73.3% of the S&P 400's have no figure.
- The lab's list of splits starts in January 2016, and WS18-NSI would have needed it from mid-2014. **The review found this and the first draft had missed it.** Such values are blank, and the entry has about 87 months.
- WS18-OCFP is close to three rows already seen. It waits for a ruling.
- The list's evidence for `cfp` seems to quote the row of the paper above the right one. Its code is of the right measure.

**The review**: a subagent that did not write the design. Twelve points, six of them to be fixed before use. Each was checked against its source and each stands. `design.md`, Section 11, says what was done.

**Not as it should be**
- One command was typed with an empty here-document in it. The hook refused it before it ran, and no file was touched.
- NBER's site refused the working paper on research spending. The published paper was read from its authors' firm's site instead.
- Desai, Rajgopal and Venkatachalam's published pages are a scan with no text. A text copy was read.

**Not done, by the rulings**: no entry registered, no feature built, no run, gate, baseline or bound, no return worked out, the data folder not opened, no call to SEC, Alpaca or Finnhub, no push.

The hand-over's commit was `3558301`. Every research test: 3,862 passed, 3 skipped, 143.66 s.

## 2026-12-27 · Five more rulings, on the design, word for word (3:52pm NZ, from the clock)

- F6. WS18-OCFP may be registered, though it is close to the site's valuation factor, WS02-CFOA and WS02-PACC. Its likeness to every row already seen is measured from values alone, and reported in the entry. Under 0.80 with every one of them, it goes ahead without another ruling. At 0.80 or more with any of them, in either index, it is the same test again: it is dropped and not replaced. The size is read without its sign.
- F7. A clear result for WS18-OCFP is always reported with those three rows beside it, and with the words that two of them already leaned the same way.
- F8. The splits of 2014 and 2015 are not pulled or read. WS18-NSI keeps its 87 months or so.
- F9. The check of the change in a share count is made, before registration and before any return is read: the twenty values farthest from zero that pass the size rule, in each index, held to the filings on disk. An error found is recorded as a known limit, or goes by the materiality rule. The size rule is not moved. If more than five of the twenty in either index are wrong, it comes back for a ruling.
- F10. For WS18-NSI and WS18-RDM the line of 0.50 stands as written.

**What was brought in line**: the design (Sections 3 to 11), the three entries' drafts and the hand-over. No definition of an entry was changed. No ruling is waited for now.

**What F9 leaves open, settled in the design's Section 8 before any value is seen**: a value that stands in several months counts once; what "wrong" means; and a value whose filing is not on disk is listed as not checked, and none is drawn in its place.

Nothing was registered, built, run, measured or pushed. The commit that holds this line runs every research test; its pass line is given in the session's last message.

That commit was `bd47ba5`. Every research test: 3,862 passed, 3 skipped, 134.57 s.

## 2026-12-27 · One more ruling, word for word (4:00pm NZ, from the clock)

- F11. The share-count check counts only if at least fifteen of the twenty in each index can be held to a filing. If fewer can, the filings that are missing are put in a request with their exact count, and nothing is registered until they are read or a ruling is given. The twenty drawn do not change.

**What was brought in line**: the design (Sections 3, 8, 9 and 10), the place for the check in WS18-NSI's draft entry, and the hand-over. No definition was changed. Nothing was registered, built, run, measured or pushed.

## 2026-12-28 · The check of the share counts: too few can be held to a filing. Stopped before registration, by ruling F11 (first commit 9:28pm, written from 9:50pm NZ, from the clock)

On arrival: the working copy clean at `5b95e51`, pull request 18 merged on `main` (`c975192`), and no other program using the data folder.

**Done**
- `3bbb1fe` `main` merged in. The log and the changelog conflicted; both sides are kept, in date order, and no line of either was lost.
- `95c93f0` the check's rule, in the text of `share_counts.py`, with 27 tests, each but two seen to fail first. Before the draw.
- `8f3d33a` the draw, made from `95c93f0`. `df95a47` what the filings on disk say, read by hand, before the outcome was worked out.
- `245a562` the outcome, and the request for the reports that are missing.
- The commit that holds this line: the hand-over, this entry, and a dated note in the design that the watchlist's rule is now ruling L5.

**Numbers** (`results/share_counts_draw_*.json`, `results/share_counts_check.json`)
- Drawn from 12,524 different pairs of counts in the S&P 500 (36,924 member months with a value) and 9,925 in the S&P 400 (28,864).
- Held to a filing: 1 of 20 and 3 of 20, where F11 asks for 15. All four right, none wrong. Not checked: 19 and 17.
- Reports missing: 69, 38 and 31, none for both indexes.
- LIN: the value -0.925, the filings' change -0.914. PR: -0.985 and -0.919. MDR: -0.910 and -0.906, and -0.887 for both.

**Found**
- Every one of the forty is a count that nearly doubled (-0.88 to -0.99). A fall in the count cannot reach half without being blank, so the farthest from zero are all on one side. The check says nothing of companies that bought shares back.

**Settled here before the draw, to be struck if wrong**: what a filing on disk is (not SEC's facts files, which the counts are made from); 75 days; and a quarter of the value's size. The reasons are in the script's text.

**Not as it should be**
- MDR's two are held to its reports of April and May 2018. Nothing on disk says what it issued after that, up to the second count's day.
- The two tests of what is on disk were written after the code they test.
- The first command to look for conflict marks was refused by the guard against here-documents. Nothing had been merged by it.
- The draw took two and a half minutes, both indexes side by side.

**The hook's times** (all NZ, 28 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `3bbb1fe` | 9:28pm, 9:32pm | 4,997 | 229.82 |
| `95c93f0` | 9:37pm, 9:40pm | 4,190 | 185.79 |
| `8f3d33a` | 9:43pm, 9:44pm | 341 | 52.82 |
| `df95a47` | 9:45pm, 9:48pm | 4,190 | 174.92 |
| `245a562` | 9:49pm, 9:50pm | 341 | 51.68 |

The first, second and fourth also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done**: the measures from values alone, and the registration. No feature was built, no entry or gate run, no return read, no IC worked out, no call made, nothing pushed.

**Waiting on the owner**: the 69 reports of `research/requests/ws_18_share_count_reports.md`, or a ruling in their place.

The hand-over's commit was `00792ff`.

## 2026-12-28 · Three more rulings, word for word, before anything is done under them (10:09pm NZ, from the clock)

On arrival: the working copy clean at `00792ff`, `main` still at `c975192`, which the branch holds, and no other program using the data folder.

- F12. The 69 reports of the request are pulled, one call each, 69 calls. The three readings written in share_counts.py before the draw stand.
- F13. The forty values drawn are all companies that issued shares, so a second check looks at the other side. In each index, the ten largest values above zero of WS18-NSI that the definition leaves standing, one for each company, its largest. Equal values go by the key, then the month. They are held to filings by the same three readings. The rule is committed before the draw. The reports it lacks may be pulled without asking again, at most 40 calls. It counts only if at least eight of the ten in each index can be held to a filing. More than two wrong in either index: back for a ruling. It changes no definition, no line and no size rule, and does not replace the check of rulings F9 and F11.
- F14. This session makes both pulls as the lead, on this branch, in commits of their own that hold only the pull's script, its tests, its manifest and its records. It is the one exception to the rule that a workstream does not pull.

## 2026-12-28 · The pull of rulings F12 to F14 (10:22pm to 10:24pm NZ, from the clock)

- The dry run counted 109 calls: the request's 69 and the second check's 40, none on both lists, 32 companies. The run made 109. **All 109 reports were saved whole, 321,145,134 bytes; none failed.** SEC only, 0.11 seconds apart, reading only the line that says who is asking.
- The script: `share_counts_pull.py`, at `7987750`. The reports: `raw/edgar_phase1/filings_read/ws_18_share_counts/`, with `tries.json`; the manifest is in git under the same path. No figure of them goes into any table.

## 2026-12-28 · The two checks of the share counts: the first passes, the second does not. Stopped before registration, by ruling F13 (first commit 10:09pm, written from 10:36pm NZ, from the clock)

**Done**
- `1518c41` rulings F12 to F14, before anything was done under them.
- `3176269` the second check's rule, in the text of `share_counts_second.py`, with 9 tests, each seen to fail first. Before the draw. `0e834b9` the draw, and the 40 reports it lacks, by name (`results/share_counts_second_lacks.json`).
- `7987750` and `2a788d3` the pull, above: its script with 8 tests, then its manifest and its record.
- `8b49f10` what the 109 reports say of the sixty values, before either outcome was worked out. The first check's earlier result was renamed `_run1` there: it was run again because the 69 reports are now on disk.
- `60a7006` the two outcomes.
- The commit that holds this line: the request marked as answered, a dated note in the design's Section 10, the hand-over and this entry.

**Numbers** (`results/share_counts_check.json`, `results/share_counts_second_check.json`)
- The first check: 20 of 20 held in each index, all forty right. The farthest from its filings is PR in the S&P 400, by 0.066.
- The second check: 10 of 10 held in each index. **Wrong: 4 in the S&P 500 (A, SEE, CPAY, JBHT), where ruling F13 allows two, and 1 in the S&P 400 (FFIN).**
- The second draw was made from the first's own tables and gave the first's own counts: 36,924 and 28,864 member months with a value. Of these 23,151 and 14,246 are above zero.
- The five wrong values stand in 16 member months. The hand-over has each with its exact counts.

**Found**
- Three of the five take shares issued for shares outstanding, one takes the shares held by non-affiliates, and one has a split put in twice. Each puts its company too high.
- **None is new.** Each fault was already in a table or a review of the program's, made for the market caps or the split list, and none of those reaches the filed counts. The hand-over says where.

**Settled here before the draw, to be struck if wrong**: "one for each company" goes by the key and by the company number in its filings, so that two tickers of one company, or one ticker under two companies' filings, are drawn once.

**How the reports were read**: a script printed only the passages that give a share count or say what changed it, and those were read. Afterwards 131 figures of the two tables were looked up again in the reports they name. Four were not in them, each for a known reason: two are the one for three worked out, one is the lab's own doubled count, and one comes from the annual report named beside it.

**Not as it should be**
- One command was typed with an empty here-document at its end. The guard refused it before it ran, and no file was touched.
- The first draft of the hand-over called three of the five faults new. The program's own records were searched after that and not before.
- That draft also carried a time a minute ahead of the clock. It was put right before the commit.

**The hook's times** (all NZ, 28 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `1518c41` | 10:09pm, 10:10pm | 341 | 85.91 |
| `3176269` | 10:12pm, 10:15pm | 4,199 | 171.28 |
| `0e834b9` | 10:17pm, 10:17pm | 341 | 46.02 |
| `7987750` | 10:19pm, 10:22pm | 4,207 | 168.56 |
| `2a788d3` | 10:24pm, 10:27pm | 4,207 | 169.95 |
| `8b49f10` | 10:30pm, 10:34pm | 4,207 | 193.63 |
| `60a7006` | 10:34pm, 10:35pm | 341 | 42.85 |

Those of over 4,000 also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, since the work stops at a check that fails**: the measures from values alone, and the registration. The program's count of tests is still 62. No feature was built, no entry or gate run, no return read, no IC worked out, no call made to Alpaca, nothing pushed.

**Waiting on the owner**: a ruling on the second check.

The hand-over's commit was `a7e0807`.

## 2026-12-29 · Three more rulings, word for word, before anything is done under them (8:49am NZ, from the clock)

On arrival: the working copy clean at `a7e0807`, `main` still at `c975192`, which the branch holds, and no other program using the data folder.

- F15. WS18-NSI's definition gains one condition, before any return is read: each of its two counts must be borne out by the average share count in the report that first gave it. The average is us-gaap WeightedAverageNumberOfSharesOutstandingBasic, over the shortest period in that report that ends nearest to the count's day, as first filed. Only splits in effect by the count's day are put into the average. If the larger of the two is more than 1.15 times the smaller, the value is blank, and no other item is tried. A count whose report gives no average stands, and how many do is reported. Two versions are measured on the sixty values already held to filings:
  - Version 1: as above.
  - Version 2: the same, but a count also stands where the lab's list of deals has a deal with an S-4 completed between the first day of the average's period and the count's day.

  The version used is the one that blanks all five wrong values and keeps the most of the fifty-five right ones; if they are equal, version 1. If neither blanks all five, WS18-NSI is dropped. The 1.15 is not moved. No other repair is made.
- F16. With the version chosen, the second check is made again by ruling F13's rule: the ten largest values above zero in each index, one for each company. A value already held to its filings keeps its verdict. Reports that are missing may be pulled without asking again, at most 40 calls, as ruling F14 allows. At least eight of the ten must be held to a filing, and no more than two may be wrong, in each index. If it does not pass, WS18-NSI is dropped and not replaced, by ruling F2, and nothing more is tried. The first check stands.
- F17. If WS18-NSI is dropped, the work goes on without another ruling: WS18-ALL is of the other two, as Section 6 of the design says. If only one entry is left, stop.

## 2026-12-29 · WS18-NSI is dropped by ruling F15; WS18-RDM is over its line. Stopped before registration, by ruling F10 (first commit 8:50am, written from 9:31am NZ, from the clock)

**Done**
- `00f3274` rulings F15 to F17, before anything was done under them. `main` had not moved.
- `cbde938` and `c7cdd05` the condition's rule for both versions, in the text of `count_averages.py`, with 44 tests, before either was measured. `296303c` the record of its table. `945cd4d` both versions measured.
- `7607bb7` the design and the drafts: when and why the condition was added, that the entry is dropped, and WS18-ALL of the other two.
- `6b0fa5a` the rule for the measures from values alone, in the text of `values_only.py`, with 22 tests, each seen to fail first. `eab09de` the measures.
- The commit that holds this line: the hand-over, this entry and a note in the design's Section 10.

**Numbers**
- On the sixty (`results/count_averages_sixty.json`): version 1 keeps one of the five wrong values and 35 of the 55 right; version 2 keeps the same one and 48. The one is FFIN. So neither blanks all five, and the entry is dropped. The right values lost, by name, are in the design's Section 12.
- Of all its values (`results/count_averages_blanks_*.json`), S&P 500 then S&P 400: version 1 blanks 848 of 36,924 (2.30%) and 921 of 28,864 (3.19%); version 2 blanks 466 (1.26%) and 567 (1.96%). By sign, version 1: above zero 1.62% and 2.41%, below zero 3.39% and 3.93%. Version 2: 1.11% and 1.74%, 1.44% and 2.15%.
  The years are in the files. A value has one count with no average in its report in 378 and 270 member months, and two in 595 and 654.
- WS18-RDM and the site's valuation factor: 0.5104 in the S&P 500, 0.4561 in the S&P 400, line 0.50 (`results/values_only_*.json`). WS18-OCFP's nearest row is price to sales: 0.6344 and 0.5607, line 0.80.
- Both have 20 names or more in 100 of the 101 months, in both indexes.

**Found**
- FFIN's report had already put a later split into its count and its average alike. So the report bears the count out, and the fault is the lab's putting the split in again. No average from the same report can show that.
- The older filing lists were fetched a day after the lab's table of filed figures was made, and date one report of Salesforce's 20 months later. The first try to make the table of averages stopped on it and wrote nothing. The table now takes each count's day from the lab's own. The hand-over has it for the lead.

**Settled here before anything was measured, to be struck if wrong**: the points under "SETTLED HERE" in `count_averages.py`. One decides the outcome: an average is taken as its report gives it, and a later split that it already holds is not taken out. The hand-over puts it to the owner.

**Not as it should be**
- The message of the last measuring commit first gave two figures from memory, 0.4556 and 0.6345, where the files say 0.4561 and 0.6344. It was not pushed. The message was put right by amending that commit, whose files did not change; the hook then ran every test. Its first form was `bb8115c`.
- A `sed -i` was typed once, on the null device. It changed no file. Two empty here-strings of the same kind of habit did nothing either.
- One of the 41 first tests of the condition passed on the empty stub, since the stub gave the "none" that it asks for.
- The measures from values took four minutes and 42 seconds, both indexes side by side, and left 1.2 GB of memory free. Run them one after the other next time.

**The hook's times** (all NZ, 29 Dec 2026; one session working)

| Commit | From | Passed | Seconds |
|---|---|---|---|
| `00f3274` | 8:50am | 341 | 50.98 |
| `cbde938` | 8:54am | 4,248 | 218.31 |
| `c7cdd05` | 9:01am | 4,251 | 207.85 |
| `296303c` | 9:06am | 341 | 50.48 |
| `945cd4d` | 9:10am | 341 | 49.29 |
| `7607bb7` | 9:14am | 341 | 49.79 |
| `6b0fa5a` | 9:17am | 4,273 | 173.62 |
| `bb8115c`, then amended | 9:25am | 341 | 59.28 |
| `eab09de` | 9:26am | 5,107 | 225.62 |

Those of over 4,000 also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done**: the second check again (there is no version to make it with, so no report was pulled), and the registration. The program's count of tests is still 62. No feature was built, no entry or gate run, no return read, no IC worked out, no call made, nothing pushed.

**Waiting on the owner**: a ruling on WS18-RDM.

The hand-over's commit was `8c25fec`.

## 2026-12-29 · Three more rulings, word for word, before anything is done under them (9:40am NZ, from the clock)

On arrival: the working copy clean at `8c25fec`, `main` still at `c975192`, which the branch holds, and no other program using the data folder.

- F18. WS18-RDM may be registered. It is 0.5104 alike with the site's valuation factor in the S&P 500 and 0.4561 in the S&P 400, where the line that brings an entry back for a ruling is 0.50. The definition is the paper's and was written before the figure was measured, every other row already seen is under 0.28, and the incremental row takes the valuation factor out. A clear result for it is always reported with the valuation factor's own rows beside it, with its incremental row, and with the words that the factor already leaned the same way. That holds in the registry entry, the findings report, the hand-over and any later summary.
- F19. WS18-NSI stays dropped. The reading of ruling F15 that was committed before the measure stands, and no other repair is made. FFIN's fault, a later split already in a report's count and put in again by the lab, is a known limit of the filed share counts.
- F20. The false-discovery step is over 65 tests: 62 and these three. Where ruling L6 says 66, it was written before WS18-NSI was dropped.

## 2026-12-29 · The three entries registered, their features built and held to the measured values; nothing run (first commit 9:40am, written from 10:16am NZ, from the clock)

**Done**
- `b4d0e2c` rulings F18 to F20, before anything was done under them. Their figures were held to the result files first.
- `5186965` the registration: WS18-RDM, WS18-OCFP and WS18-ALL in one commit, before any feature file existed. No draft spoke of WS18-NSI as an entry, and WS18-ALL has the words on banks. Only the six marked places differ from the drafts. The 116 figures filled in were looked up again in their files, and none is wrong. The
  registry check names no problem. The count of tests is 65.
- `a5efc8a` the features, with 42 tests. 41 failed on an empty stub. The other, a scan of the modules, was seen to fail with a forbidden import put in.
- `86938b8` the rule of the comparison with the measured values, with 11 tests, before its first run. `39c4a84` and `148a1f5` its results.
- `8b79be5` enough values, in both indexes, made side by side.
- `d675344` the three run scripts, with 13 tests. Ten failed on a stub. The other three test the features, which were there, and were seen to fail with a table that no entry reads.
- The commit that holds this line: the hand-over, this entry and a dated note in the design's Section 10.

**Numbers**
- Every value is the same to the last digit, S&P 500 then S&P 400, of 50,953 and 40,400 member months: values in 15,375 and 10,572 (WS18-RDM), 37,178 and 27,789 (WS18-OCFP), 37,703 and 28,296 (WS18-ALL). None differs, so there is none to name (`results/features_match_*.json`).
- 20 names or more in 100 of the 101 months for each of the three, in both indexes (`results/enough_values_*.json`).

**Found**
- The result files of the measure hold no value, only what was found of them. So the comparison makes the values again by the script that measured them, and shows that they give back every count, share and likeness in those files.
- The lab's helper for filed figures stops with a KeyError in a month where no name has a figure a year before and some figure was filed again. No real month is like that. The made-up month in the tests was given a company with two years; the lab was not changed. The hand-over has it for the lead.

**Settled here, to be struck if wrong**
- The place in WS18-RDM's entry for "the ruling given" holds ruling F18 word for word, and the valuation factor's own rows, as WS18-OCFP's draft already had them.
- "The run scripts, one for each entry, by the pattern of WS-02's": three files with WS-02's lines, where WS-02 had one file that took the entry's name.

**Not as it should be**
- One command was typed with an empty here-document in it. The guard refused it before it ran, and no file was touched.
- One command moved the shell into a folder, and the next two found no files. They read and changed nothing.
- The first form of `features_match.py` started the scratch database by way of another script, which the lab's scan does not accept. The scan was run before the commit and showed it, and the script was put right.
- The comparison for the S&P 400 was first started before the S&P 500's file was committed. It refused to run, as it should.

**The hook's times** (all NZ, 29 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `b4d0e2c` | 9:40am, 9:41am | 341 | 37.22 |
| `5186965` | 9:42am, 9:45am | 4,273 | 149.05 |
| `a5efc8a` | 9:51am, 9:54am | 4,315 | 182.14 |
| `86938b8` | 9:56am, 9:59am | 4,326 | 192.90 |
| `39c4a84` | 10:00am, 10:01am | 341 | 48.09 |
| `148a1f5` | 10:02am, 10:03am | 341 | 47.52 |
| `8b79be5` | 10:09am, 10:10am | 341 | 55.32 |
| `d675344` | 10:11am, 10:15am | 4,339 | 194.30 |

Those of over 4,000 also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, by the instructions**: no entry or gate run, no return read, no IC worked out, no call made to SEC or Alpaca, nothing pushed. No definition was changed.

**Next**: a checking session, by the prompt in the hand-over. Nothing waits on the owner.

## 2026-12-29 · The check before the runs, by a session that did not build the features: nothing found stops them. Stopped for a ruling on what was found (first commit 7:16pm, written from 8:13pm NZ, from the clock)

On arrival: the working copy clean at `6407439`, `main` at `c975192`, which the branch holds, so nothing was merged. `RESEARCH_DATA_ROOT` was set to the main folder's `research/data`.

**Done** (all in `research/reviews/ws_18/`, with tests in `tests/research/ws_18/test_review_*.py`)
- `f9c0dd9` a second version of the three values, written blind from the registry's words and the lab's tables, and the rule for "the same value", in the text of `own_values.py`, with 32 tests, each seen to fail first. Before `research/lab/features/ws_18/`, `filed.py`, `combination.py`, `values_only.py` or `features_match.py` was opened.
- `67c1248` a slip in its summary put right. `7196f8a` and `11b67c5` its values, S&P 500 and S&P 400.
- `5c5154d` the comparison with the features' own, 5 tests. `cde6662` and `7734406` its results.
- `9c3638a` the rules of the days check and of the registry check, 8 and 7 tests. `c87b706` and `94022b9` the days. `851f19c` the registry.
- `4954dba` the rule of the draw of twenty values, 5 tests, and fifteen faults to plant, 17 tests. `b403cc5` the draw. `6c41135` what was followed by hand, its check, and the faults' result.
- `6c41135` and `e876343` a count that the days check asked for: how often the first tag's figure is older than one the second tag has, 3 tests.
- The commit that holds this line: the count's S&P 400 file, the review `before_the_runs.md`, the hand-over and this entry.

**Numbers** (each in `research/reviews/ws_18/results/`)
- The values (`compare_values_*.json`): S&P 500 then S&P 400, of 50,953 and 40,400 member months, with a value in both versions 15,375 and 10,572 (WS18-RDM), 37,178 and 27,789 (WS18-OCFP), 37,703 and 28,296 (WS18-ALL). Every one the same to the last digit, the two hashes equal, and none in one version only.
- The days (`days_*.json`): 17,682 and 13,107 figures behind a value. On the filing day 17,678 and 13,101; one day after 4 and 4; eight days after 0 and 1; more than ten days after 0 and 1; before the filing 0 and 0.
- The registry (`registry_held.json`): the same words but for six marked places; 152 figures filled in, none wrong; the count of tests 65.
- The faults (`planted_faults.json`): 42 tests pass with none, and each of fifteen fails one or more.
- By hand (`by_hand.json`): 20 drawn, 20 followed, none with a problem.
- The first tag's older figure (`first_tag_older_*.json`): WS18-RDM 25 of 15,375 values and 4 of 10,572; WS18-OCFP 28 of 37,178 and 41 of 27,789.

**Found**
- Nothing that changes a value, lets in something not public on the day, or makes a run script do other than the skill says.
- One figure is dated 111 days after the part that ends on its day: NJR's cash flow to June 2016, behind 2 values. Its year was first filed under the first tag that late, and the second tag had a newer year by then. It is the definition's rule on the two tags, and the count above is its size.
- The registry's words do not say which of a year as filed and twelve months put together is taken for one day. 36 and 6 values of WS18-OCFP turn on it, and both versions read it the same way.
- The valuation factor's 2021 to 2026 rows that both entries quote are report 00's. The lab's baseline of 28 Dec 2026 gives the S&P 400 as +0.0229 to +0.0230 (t 1.35), where the entries have +0.0249 (t 1.48).

**Settled here before anything was measured, to be struck if wrong**
- How the registry's words were taken for the second version: the list in `own_values.py`'s opening text.
- "The same value": the same names, every value within 1e-12 of the larger (1.5e-12 for the combination), and the same ranks.
- The filing day of twelve months put together is that of the part that ends on its day.
- "Ten values in each index, five of each entry": five of WS18-RDM and five of WS18-OCFP. WS18-ALL has no figure to follow, and its arithmetic is held by the comparison.

**Not as it should be**
- The second version's summary stopped on a name with no SIC code, at its first run. Nothing had been written. A test was added and seen to fail, and it was put right in `67c1248`.
- The tests of `planted_faults.py` and of `first_tag_older.py` were written after the code they test.
- The rule of `first_tag_older.py` was written after NJR's case had been seen, as its text says.
- A made-up figure in a test of the registry check sat on a rounding edge. It was put right before its commit.
- The review's first draft gave 86 tests, fourteen and six, and one value from the second tag, where the files say 78, fifteen and five, and two. It also named companies where it now gives their keys. Put right before the commit.
- CBRL's row of `by_hand_followed.csv` gained the note "the second tag" after its first commit. No figure of it changed.
- The hand-over's first draft carried a time two minutes ahead of the clock. It was put right before the commit.

**The hook's times** (all NZ, 29 Dec 2026; one session working)

| Commit | From | Passed | Seconds |
|---|---|---|---|
| `f9c0dd9` | 7:16pm | 4,371 | 214.54 |
| `67c1248` | 7:20pm | 4,372 | 202.26 |
| `7196f8a` | 7:24pm | 341 | 53.47 |
| `11b67c5` | 7:25pm | 341 | 53.36 |
| `5c5154d` | 7:29pm | 4,377 | 194.37 |
| `cde6662` | 7:39pm | 341 | 45.32 |
| `9c3638a` | 7:40pm | 4,392 | 171.50 |
| `7734406` | 7:48pm | 341 | 51.15 |
| `4954dba` | 7:49pm | 4,414 | 188.29 |
| `c87b706` | 7:53pm | 341 | 58.69 |
| `94022b9` | 7:56pm | 341 | 48.04 |
| `851f19c` | 7:58pm | 341 | 55.21 |
| `b403cc5` | 8:00pm | 341 | 47.66 |
| `6c41135` | 8:04pm | 4,417 | 212.81 |
| `e876343` | 8:08pm | 341 | 51.32 |

Those of over 4,000 also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, by the instructions**: no entry or gate run, no return read, no IC worked out, no call made, nothing pushed, and nothing of the workstream's features, tests, run scripts or registry changed.

**Next**: a ruling on what the review found. Then the runs, by the prompt in the hand-over.

## 2026-12-29 · One more ruling, word for word, before any run (8:42pm NZ, from the clock)

On arrival: the working copy clean at `81d2a01`, `main` still at `c975192`, which the branch holds, so nothing was merged, and no other program using the data folder.

- F21. The findings of research/reviews/ws_18/before_the_runs.md are accepted, and the runs go ahead. The five known limits stand and go in the findings report, under "Data". No definition, feature, test or run script is changed for them. The registry's words stay as they are. Wherever the valuation factor's 2021 to 2026 rows are given beside a result, both records are given and named: report 00's, and the lab's baseline of 28 Dec 2026. The count of tests in research/HANDOFF.md and WS-18's place in PROGRAM.md are put right by the lead at the merge.

## 2026-12-29 · The six runs: "not shown" for all three entries (first run 8:43pm, written from 9:36pm NZ, from the clock)

**Done**: each entry ran once in each index, one run at a time, from the working copy's top, with `RESEARCH_DATA_ROOT` set to the main folder's `research/data` and nothing else running. Each run's four files were committed unchanged before the next run. No report is stamped, no run stopped partway, and each ran on the pinned engine from a clean working copy.

| Run | From commit | Started, ended (NZ) | Took | Its files |
|---|---|---|---|---|
| WS18-RDM, S&P 500 | `671aa09` | 8:43:07pm, 8:50:31pm | 7 min 24 s | `87ba7b7` |
| WS18-RDM, S&P 400 | `87ba7b7` | 8:51:39pm, 8:57:11pm | 5 min 32 s | `19df62c` |
| WS18-OCFP, S&P 500 | `eb5a524` | 8:59:15pm, 9:07:47pm | 8 min 32 s | `b954a8d` |
| WS18-OCFP, S&P 400 | `b954a8d` | 9:08:50pm, 9:15:38pm | 6 min 48 s | `5c78147` |
| WS18-ALL, S&P 500 | `c9a27a2` | 9:18:13pm, 9:26:57pm | 8 min 44 s | `23e10d2` |
| WS18-ALL, S&P 400 | `23e10d2` | 9:27:57pm, 9:34:12pm | 6 min 15 s | `ace11eb` |

**Numbers** (rank IC at 21 trading days, every month, 100 dates in each; `results/WS18-*_sp500.json` and `_sp400.json`). The verdict is the S&P 500 report's and the clause the S&P 400 report's, in their own words. The bars are those each report judges its row by: at 5%, and at 0.5% for WS18-ALL in the S&P 500.

| Entry and index | Mean IC | t | Student's bar | Noise bar | The report's words |
|---|---|---|---|---|---|
| WS18-RDM, S&P 500 | +0.0329 | 2.19 | 1.98 | 2.40 | not shown |
| WS18-RDM, S&P 400 | +0.0042 | 0.28 | 1.98 | 1.96 | on the predicted side: yes |
| WS18-OCFP, S&P 500 | +0.0003 | 0.02 | 1.98 | 2.23 | not shown |
| WS18-OCFP, S&P 400 | +0.0036 | 0.21 | 1.98 | 2.07 | on the predicted side: yes |
| WS18-ALL, S&P 500 | +0.0083 | 0.51 | 2.87 | 3.24 | not shown |
| WS18-ALL, S&P 400 | +0.0025 | 0.17 | 1.98 | 2.12 | on the predicted side: yes; clears both bars at 5%: no |

The rows judged by their sign, in the S&P 500's reports ("the predicted sign", and for the incremental row "in the predicted direction"). No verdict is taken from them.

| Entry | Discovery | Validation | Incremental |
|---|---|---|---|
| WS18-RDM | yes (+0.0397) | yes (+0.0179) | yes (+0.0190) |
| WS18-OCFP | no (-0.0177) | yes (+0.0402) | no (-0.0134) |
| WS18-ALL | no (-0.0036) | yes (+0.0346) | no (-0.0041) |

- The verdict at 63 and at 126 trading days, on the fixed offset, by both bars: "no" for every entry in both indexes. It is not part of a tier's rule.
- **By the design's Section 7, written before any run**, WS18-RDM falls under "a result close to the bar": on the predicted side with a t at or above about 1.66. What that section says of one holds: it is "not shown", and is treated in every way as any other "not shown". The word gives it no second look, no other window and no other universe.
- The results are in the registry in the reports' own words: `eb5a524`, `c9a27a2`, `cd041eb`.
- No result is clear, so the words and rows of rulings F7 and F18, which go beside a clear result, are not called for.

**The hook's times** (all NZ, 29 Dec 2026; one session working)

| Commit | From | Passed | Seconds |
|---|---|---|---|
| `671aa09` | 8:42pm | 341 | 47.36 |
| `87ba7b7` | 8:50pm | 341 | 52.16 |
| `19df62c` | 8:57pm | 341 | 53.16 |
| `eb5a524` | 8:58pm | 341 | 48.59 |
| `b954a8d` | 9:07pm | 341 | 45.38 |
| `5c78147` | 9:15pm | 341 | 70.81 |
| `c9a27a2` | 9:17pm | 341 | 57.92 |
| `23e10d2` | 9:27pm | 341 | 47.81 |
| `ace11eb` | 9:34pm | 341 | 45.77 |
| `cd041eb` | 9:35pm | 341 | 45.30 |

All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, by the instructions**: the false-discovery step and ruling L5, the watchlist's rule, are not applied; both wait for the closing report. No definition, feature, test or run script was changed, no entry was run twice, no call was made, and nothing was pushed.

**Next**: the findings report, by the prompt in the hand-over. Nothing waits on the owner before it.

The hand-over's commit was `57ae891`.

## 2026-12-30 · The findings report: not shown for all three entries (first commit 7:11am, written from 7:29am NZ, from the clock)

On arrival: the working copy clean at `57ae891`, `main` at `c975192`, which the branch holds, so nothing was merged.

**Done**
- `cdc146a` the rules of two files on size, `power.py` and `left_possible.py`, with 14 tests, each seen to fail on a stub first. The methods and the words are WS-02's and its review's, unchanged and with their own functions. On WS-02's committed reports they give WS-02's committed figures again. Committed before either was worked out for WS-18.
- `67d9e83` the two files: `results/power.json` and `results/left_possible.json`.
- `e4b758e` the report, `research/findings/ws_18.md`, with the script that makes it (`findings.py`), its words (`findings_words.md`, in which no figure is typed) and its 120 tests.
- The commit that holds this line: the hand-over and this entry.

**Numbers** (`results/power.json`, `results/left_possible.json`)

The chance that an entry clears both of its bars in the S&P 500, by formula, had its true rank IC been of that size:

| Entry | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|
| WS18-RDM | 4.4% | 14.8% | 34.8% | 82.1% |
| WS18-OCFP | 4.8% | 12.8% | 27.2% | 67.4% |
| WS18-ALL | 0.5% | 2.5% | 8.8% | 43.7% |

- By WS-02's words, at 0.01, 0.02 and 0.03 all three entries would mostly have been missed, and at 0.05 none would almost surely have been seen.
- The months are consistent with a true rank IC of 0.01, 0.02 and 0.03 for all three entries in both indexes. 0.05 is outside for WS18-OCFP and WS18-ALL in the S&P 500 and for all three in the S&P 400, each by itself, and inside for WS18-RDM in the S&P 500. Zero is at the edge for WS18-RDM in the S&P 500 and inside everywhere else.
- Of WS18-ALL's name-months, 39.4% in the S&P 500 and 35.6% in the S&P 400 rest on both entries, counted from `results/features_match_*.json`.
- The lab's sectors for technology, health care and industry hold 83.4% and 85.8% of WS18-RDM's values, counted from its reports' own coverage.

**Settled here, to be struck if wrong**
- The report has the part on what each result leaves possible as well as the part on what each test could see, since WS-02's report has both. "All three read at once" is at a level of 1 - 0.05 / 3, where WS-02 had eight entries.
- The input to the false-discovery step is copied from each report into the rules table, as in WS-02's report. Nothing is said of how it would come out. Nor is it said of any entry whether it meets ruling L5.
- WS18-RDM's sector-neutral row is given with its t and the words "no verdict", in a table of its own.
- The valuation factor's rows are in one place only, under "Data", with both records named.
- The parts of the template that need a paper use what the design and WS-02's notes had opened. No record was looked up, since no call was to be made: two of the five papers have none beside them, and the report says so.

**How the tests were tried**
- Of the first 99 tests of the report 94 failed on an empty stub. The other five ask that something is absent, and pass on an empty file. Each was seen to fail with a forbidden sentence or figure planted, in a copy or in the test beside it.
- The report's 644 figures with a decimal point were changed one at a time in a copy. All change what the script gives, so the test that holds the report to the letter sees each. At first some were seen by that test alone, the headline's sentence on WS18-RDM and the sectors' table among them. 16 tests were added for them after the report was written. 18 are left: section numbers, sizes that a sentence supposes, words copied from the design, and DOIs. None is a result.

**Not as it should be**
- The first draft said a little more than its evidence in places: that the bars were set before any run, where the noise bar is made in it; that the months "could see only a large effect"; that WS18-RDM "leans on" the valuation factor, where what was measured is a likeness of ranks; and two counts of the whole market cap table without saying so. It also left out that zero is still at the edge for WS18-RDM with all three read at once. Five tests were added and one was made to ask more, all six were seen to fail, and the words were put right before the commit.
- The script refused its first run, since it took "Ruling" with a capital for a typed figure. 74 tests failed on the report that was still empty. The pattern was put right.
- A `sed -i` was typed once, on a scratch script outside the project. No file of the project was touched by it.

**The hook's times** (all NZ, 30 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `cdc146a` | 7:11am, 7:14am | 4,431 | 178.90 |
| `67d9e83` | 7:14am, 7:15am | 341 | 62.55 |
| `e4b758e` | 7:25am, 7:29am | 4,551 | 188.46 |

Those of over 4,000 also skipped 3. All are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, by the instructions**: no entry was run again and none registered; no definition, feature, run script, result file or registered word was changed; the false-discovery step and ruling L5 are not applied; no call was made; nothing was pushed.

**Next**: the red team, by the prompt in the hand-over.

## 2026-12-30 · The red team: nothing found changes a verdict; one medium issue and eight low (first commit 8:10am, written from 8:24am NZ, from the clock)

By a session that did not write the report, build the features or make the runs. On arrival: the working copy clean at `d231db9`, `main` at `c975192`, which the branch holds. `RESEARCH_DATA_ROOT` was the main folder's `research/data`, and no other program used the data folder.

**Done**
- `ece7827` the rules of two checks, each in its own script's text, with 24 tests, each seen to fail on an empty stub first: `research/reviews/ws_18/numbers_again.py` and `process_order.py`. Committed before either was run.
- `1b58a12` their two results, `results/numbers_again.json` and `results/process_order.json`, made at `ece7827`.
- The commit that holds this line: the review, `research/reviews/ws_18_review.md`, the hand-over and this entry.

**Numbers** (`research/reviews/ws_18/results/numbers_again.json`, `process_order.json`)
- Of 676 figures held to the six reports, `power.json`, `left_possible.json` and the findings report as printed, 675 come back. The one that does not: WS18-ALL's share of all the noise beyond its t in the S&P 400, 0.8728 in the report and 0.8727 made again, which turns on four noise values saved as 0.1676 beside a t of 0.16763. It is used nowhere in the findings.
- The chances by formula are within 0.00001 of `power.json` and by blocks within 0.7 points; every end of a block interval is within 0.10 of a standard error; all 60 words are the same.
- WS18-RDM in the S&P 500: t 2.19, Student's bar 1.98, the noise bar made again 2.40. The bars of the five sets of 4,000 saved noise values are 2.40, 2.41, 2.42, 2.34 and 2.36. Of all 20,000, 1,477 are at or beyond the t (7.4%). The chance that a new draw's bar is at or below the t is about 2 in a million. By the word fixed beforehand, another draw could not have changed the verdict, short of a chance under 1 in 1,000.
- All ten rules on the order of the commits and on each run's record hold: registered at `5186965`, the features at `a5efc8a`, the same lab, features and engine at the check (`81d2a01`) and at each run, the pinned engine `403f7325`, one run each, each run file with one commit, no day from June 2024 on in any report.

**What was found** (`research/reviews/ws_18_review.md`)
- High: none. No verdict and no figure is wrong.
- Medium, one: two figures with no verdict stand where they read as evidence against WS18-RDM. The size of its S&P 400 figure ("near zero", findings lines 9 and 165), and the table of its sector-neutral row with a t (lines 170 to 175), which this log had put forward "to be struck if wrong". The review gives the words that would settle each.
- Low, eight, in one table, each with its words: a sentence that can be read as WS18-RDM's three signs holding in the S&P 400; "each entry's test plan", where WS18-ALL's says nothing of its chances; that the two entries' values were made before registration, with no return read; a range that mixes the combination with the two signals; "Of those, 7.5%"; WS18-ALL's 1,050 and 2 values left out of the second known limit; figures left out on both sides of a reason; and "No red team has read this report yet".

**The papers**
- All five have a record in Crossref's index, and the two that had none beside them now have one in the review: 10.1111/0022-1082.00411 and 10.2308/accr.2004.79.2.355. The abstracts of three were read there. A helper session looked first; each thing it handed back was looked up again here before it was used.
- The list's table was read at its own repository: `RD` and `cfp` are both predictors rated `1_clear`, so tier A is right, and release v2.1.0 is of 27 Oct 2026.
- **Not checked**: Hou, Xue and Zhang's table. The publisher's page shows the abstract alone without a subscription, and no other copy was opened. No call was made to SEC, Alpaca or Finnhub.

**Not as it should be**
- A count in the review's first draft was wrong and was put right before the commit: 36 noise bars, where it is 42, seven a report.
- A shell command changed folder once, into the results folder, to read a report. The next command went back to the working copy's top. Nothing was written from there.

**The hook's times** (all NZ, 30 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `ece7827` | 8:10am, 8:14am | 4,575 | 230.67 |
| `1b58a12` | 8:15am, 8:16am | 461 | 48.83 |

The first also skipped 3. Both are under the five-minute line. This commit's own line is given in the session's last message.

**Not done, by the instructions**: no entry was run and the harness was not called; nothing was registered; no definition, feature, run script, result file, registered word or line of the findings report was changed; the false-discovery step and ruling L5 are not applied; no idea, variant or second look is proposed; nothing was pushed.

**Next**: a session that settles what the review found, by the prompt in the hand-over.

## 2026-12-30 · Two more rulings, on the review, word for word, before any file is changed under them (8:42am NZ, from the clock)

On arrival: the working copy clean at `6629a57`, `main` at `c975192`, which the branch holds, so nothing was merged.

- F22. All nine issues of research/reviews/ws_18_review.md are accepted, and each is settled in the review's own words, the paragraph and table of WS18-RDM's sector-neutral row struck as it says. The review's paragraph on the tier, read at the list's own repository, stands.
  - **Issue 2, settled after F22 was recorded** (30 Dec 2026). The review's words for it, "which is all Section 6.4 asks of that index", were right for the two entries of tier A and not for WS18-ALL: of a tier B entry Section 6.4 also asks for both bars at 5% in the S&P 400. These words take their place: "WS18-RDM has all three signs as predicted in the S&P 500. In the S&P 400 the headline of each of the 3 entries is on the predicted side, which is all Section 6.4 asks there of the 2 entries of tier A. Of WS18-ALL, tier B, it also asks for both bars at 5%, which it does not clear." The rest of issue 5's sentence becomes a sentence of its own, and issue 8 is used as written.
- F23. Hou, Xue and Zhang's table may be read at the authors' own site, global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf, to close what the review could not check. If a quoted figure differs from it, the report's words are put right and the registry's are not changed.

Ruling L7, on the words of ruling L5, is the lead's and is in `research/LOG.md`, 30 Dec 2026.

## 2026-12-30 · The review's nine issues settled, and the paper's table read: every figure quoted is right (first commit 8:42am, written from 9:03am NZ, from the clock)

By the lead's session. `RESEARCH_DATA_ROOT` was the main folder's `research/data`. No entry was run, no return was read and no call was made to SEC, Alpaca or Finnhub.

**Where each issue is settled**, all at `be33581`, through `findings_words.md` and `findings.py`. The report's sentences, by part:

| Issue | Where in the report | How |
|---|---|---|
| 1 (medium) | "Bottom line"; WS18-RDM, "In plain words" | The review's words. The size of the S&P 400 figure is no longer told as a reason. The paragraph and the table of the sector-neutral row are struck, and the one count is kept where the review puts it |
| 2 | "Section 6.4's rules, entry by entry" | The words under ruling F22, above, in place of the review's |
| 3 | "What each test could see" | The review's words |
| 4 | "Hypotheses tested" | The review's words |
| 5 | "Bottom line" | The review's words, and the rest of the old sentence as one of its own: "With a true rank IC of 0.03 an entry clears its bars 8.8% to 34.8% of the time." |
| 6 | WS18-RDM, "In plain words" | The review's words |
| 7 | "Known limits", the second | The review's words |
| 8 | WS18-RDM, "Why it may have failed" | The review's words. Its two figures come from `paper_rows.csv` |
| 9 | "Risks to these conclusions" | The review's words, moved to the end of "What was checked". Under the old heading, "What was not", they would have said the opposite. That heading is gone |

No verdict and no figure changed. 13 tests were seen to fail on the old words first: nine new ones and one more for issue 1's table, and three that had held the old words. The review and its files are not edited.

**Hou, Xue and Zhang's Table 3** (ruling F23)
- **Read**: the published pages at the authors' own site, global-q.org, fetched at 8:40am NZ on 30 Dec 2026 (115 pages, 859,985 bytes). The row `Ocp` is on page 25 of the file (the journal's 2043) and `Rdm` on page 33 (2051); the note under the table is on page 44. The text was taken out in two reading orders, which agree. For the right-hand half of the `Ocp` row the page itself was looked at as well.
- **Both rows as printed are in `paper_rows.csv`**, all eight columns.
- **The columns marked SS**: by the note and by the text of the paper's Section 3.2, they are the same procedures "in the shorter, original samples". So "in the first paper's own years" is right.
- **The definitions**: A.5.4 keeps only companies with positive research spending, and A.2.24 leaves out those whose operating cash flow is not above zero, as the registry says. The rows start in July 1976 and July 1972.
- **Held to every place that quotes them**: the findings, the registry, the design, the planning note and its table of ideas, and two literature notes (`tests/research/ws_18/test_paper_rows.py`, 26 tests, 24 of them seen to fail on an empty stub). Every figure is the paper's. Nothing had to be put right, in the report or elsewhere.
- The planning note still says of research spending "not confirmed". It is a record of its day; the design and this entry settle it.

**The list's two rows** (issue 8)
- **Read**: `SignalDoc.csv` in OpenSourceAP/CrossSection at commit `9f053398`, at 8:56am NZ on 30 Dec 2026, 331 rows.
- `RD`: "R&D over market cap", predictor, `1_clear`, Stock Weight "EW", test "port sort no LS", table "4, first year".
- `cfp`: "Operating Cash flows to price", predictor, `1_clear`, Stock Weight "EW", test "port sort", table "2E R1", 1.275, t 2.77.
- So the list's own evidence for both is an equal-weighted sort, as the report now says, and tier A is right for both.

**Not as it should be**
- The paper was fetched at 8:40am, two minutes before the ruling that allows it was written down. It changed nothing.
- An empty here-document was typed once. The guard refused the command, and nothing ran.
- One of the review's sentences, issue 2's, was wrong for WS18-ALL. The work stopped on it until its new words were ruled.
- This entry's own time was first written as 9:04am, under a minute ahead of the clock, and was committed so at `bcb5b47`. Put right in the next commit.

**The lead's check of the branch** (9:03am NZ): each of the 80 commits from `main` to `be33581`, by the files it touches. Nothing is outside `PROGRAM.md` Section 9's list but what the hand-over names: the 11 files of `lead/next-workstream`, in its own six commits; the pull's manifest, by ruling F14; and the lead's own log and changelog (ruling L7, and the merge of `main`, which kept both sides). The lab's shared code, the lead's registry files and `engine/` are not touched. No result file was written over: the two that were removed under their name were renamed `_run1` first. The review, the registry, the features, the design and every result file are as they were at `6629a57`.

**The hook's times** (all NZ, 30 Dec 2026; one session working)

| Commit | From, to | Passed | Seconds |
|---|---|---|---|
| `46c6247` | 8:42am, 8:43am | 461 | 57.91 |
| `be33581` | 8:59am, 9:02am | 4,584 | 200.08 |
| `bcb5b47` | 9:03am, 9:06am | 4,610 | 172.22 |

The last two also skipped 3. All are under the five-minute line. The lead's last commit's own line is given in the session's last message.

**WS-18 is closed.** What is left is the closing report's and the lead's: `research/HANDOFF.md`.
