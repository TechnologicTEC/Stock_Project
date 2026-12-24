# WS-02 hand-over: quality and profitability

Written 25 Dec 2026, from 11:33am NZ (from the clock), at the end of part 4, the runs. The sections on coverage, lost values and decisions are part 3's, of 24 Dec 2026.

## Where it stands

- **All eight entries are run, in both indexes, once each**, in the list's order, `WS02-ALL` last. **All eight read "not shown".** Each result is in the registry
  in its two reports' own words.
- **No report is stamped, no run stopped partway and none was refused.** All 16 reports are whole and on the pinned engine, with the coverage below to the
  name-month, in every year.
- **The findings report is not written.** Nothing is pushed. No entry was changed, added, dropped, reordered or run again, so the
  program's count of tests is still 62.
- The seven entries and `WS02-ALL` were registered (`8d8262a`), built (`045564b`) and checked by a second session before any run
  (`research/reviews/ws_02/pre_run_check.md`). `main` was merged at `d46821f`, with the tables of filed figures made again on 24 Dec 2026.

## The results

At 21 trading days, on 101 months (January 2016 to May 2024), from the 16 reports in `results/`. The mean IC, the t, the bars, the verdict and the FDR input are the S&P 500's.
The verdict is held to both bars at the tier's level. A sign row's "yes" is the report's own: on the predicted side. In brackets, its mean IC.

| Entry | Tier, bars at | Mean IC | t | Student's bar | Noise bar | Verdict | The S&P 400's clause | Predicted sign, S&P 500: discovery / validation | Predicted sign, S&P 400: discovery / validation | Incremental IC, S&P 500 / S&P 400 | FDR input |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WS02-GPA | A, 5% | -0.0020 | -0.14 | 1.98 | 2.31 | not shown | on the predicted side: no | yes (+0.0063) / no (-0.0207) | no (-0.0129) / yes (+0.0021) | -0.0148 (no) / -0.0058 (no) | 0.9079 |
| WS02-NOA | A, 5% | +0.0142 | 1.83 | 1.98 | 2.25 | not shown | on the predicted side: yes | yes (+0.0195) / yes (+0.0023) | yes (+0.0124) / no (-0.0151) | +0.0040 (yes) / +0.0043 (yes) | 0.1009 |
| WS02-INVCH | A, 5% | +0.0017 | 0.15 | 1.98 | 2.34 | not shown | on the predicted side: yes | no (-0.0046) / yes (+0.0158) | yes (+0.0034) / yes (+0.0083) | -0.0018 (no) / +0.0068 (yes) | 0.9021 |
| WS02-PACC | A, 5% | -0.0045 | -0.42 | 1.98 | 2.24 | not shown | on the predicted side: no | no (-0.0073) / yes (+0.0018) | yes (+0.0066) / no (-0.0251) | -0.0070 (no) / -0.0051 (no) | 0.7251 |
| WS02-ACCR | A, 5% | -0.0150 | -1.43 | 1.98 | 2.04 | not shown | on the predicted side: no | no (-0.0206) / no (-0.0024) | no (-0.0079) / yes (+0.0007) | -0.0181 (no) / -0.0174 (no) | 0.1781 |
| WS02-CFOA | B, 0.5% | +0.0178 | 1.44 | 2.87 | 3.26 | not shown | on the predicted side: yes, clears both bars at 5%: no | yes (+0.0217) / yes (+0.0091) | yes (+0.0033) / yes (+0.0208) | +0.0127 (yes) / +0.0124 (yes) | 0.2167 |
| WS02-DGPA | B, 0.5% | -0.0136 | -1.23 | 2.87 | 3.28 | not shown | on the predicted side: no, clears both bars at 5%: yes | no (-0.0179) / no (-0.0040) | no (-0.0309) / no (-0.0053) | -0.0212 (no) / -0.0210 (no) | 0.3064 |
| WS02-ALL | B, 0.5% | +0.0041 | 0.51 | 2.87 | 3.25 | not shown | on the predicted side: no, clears both bars at 5%: no | yes (+0.0047) / yes (+0.0028) | no (-0.0081) / no (-0.0027) | -0.0096 (no) / -0.0097 (no) | 0.6640 |

**How WS02-DGPA's clause reads.** The bars are asked of the size of the t and not of its side. In the S&P 400 its mean IC is -0.0230 and its t -2.32, beyond both
bars at 5% (1.98 and 2.05) on the side that was not predicted.

## The coverage, before and after the new tables

S&P 500 / S&P 400, from `results/coverage_change_*.json`. The share is of the member months that are not financial companies: 40,972 / 30,591 of
50,953 / 40,400. The side before gives part 2's figures again, or the script stops.

| | Name-months before | After | Share before, % | Share after, % | Names in the middle month, after |
|---|---|---|---|---|---|
| WS02-GPA | 25,071 / 20,400 | 25,062 / 20,400 | 61.2 / 66.7 | 61.2 / 66.7 | 264 / 202 |
| **WS02-NOA** | 35,519 / 25,849 | 30,472 / 21,731 | 86.7 / 84.5 | **74.4 / 71.0** | 302 / 216 |
| WS02-INVCH | 28,965 / 21,240 | 28,681 / 21,052 | 70.7 / 69.4 | 70.0 / 68.8 | 285 / 208 |
| WS02-PACC | 37,649 / 27,629 | 37,640 / 27,627 | 91.9 / 90.3 | 91.9 / 90.3 | 386 / 277 |
| **WS02-ACCR** | 22,735 / 17,721 | 17,283 / 13,200 | 55.5 / 57.9 | **42.2 / 43.1** | 169 / 129 |
| WS02-CFOA | 38,370 / 28,242 | 38,361 / 28,240 | 93.6 / 92.3 | 93.6 / 92.3 | 392 / 283 |
| WS02-DGPA | 23,891 / 19,600 | 23,597 / 19,360 | 58.3 / 64.1 | 57.6 / 63.3 | 241 / 191 |
| WS02-ALL | 35,096 / 25,945 | 33,328 / 24,639 | 85.7 / 84.8 | 81.3 / 80.5 | 339 / 246 |

By year, after (before), % of the companies that are not financial. The other five move by 1.2 points at most in any year.

| Year | WS02-NOA, S&P 500 | S&P 400 | WS02-ACCR, S&P 500 | S&P 400 | WS02-ALL (four of the seven), S&P 500 | S&P 400 |
|---|---|---|---|---|---|---|
| 2016 | 69.0 (84.4) | 66.3 (82.6) | 33.7 (50.9) | 40.1 (56.1) | 73.9 (80.3) | 77.7 (82.6) |
| 2017 | 68.3 (83.3) | 65.0 (79.6) | 36.3 (52.0) | 40.5 (56.3) | 73.6 (79.0) | 74.0 (78.5) |
| 2018 | 68.2 (80.9) | 62.8 (77.5) | 39.0 (53.6) | 38.7 (53.6) | 73.4 (78.1) | 70.7 (76.1) |
| 2019 | 71.6 (84.1) | 68.6 (83.1) | 41.7 (55.1) | 42.7 (57.5) | 79.4 (83.5) | 77.6 (81.7) |
| 2020 | 76.5 (88.0) | 74.6 (88.0) | 42.8 (56.1) | 44.7 (60.5) | 85.8 (88.9) | 84.7 (88.6) |
| 2021 | 78.4 (89.1) | 74.5 (86.7) | 43.6 (54.9) | 42.5 (57.9) | 86.4 (89.5) | 85.0 (88.7) |
| 2022 | 78.9 (89.6) | 76.2 (87.6) | 46.8 (57.1) | 45.2 (59.0) | 86.8 (90.9) | 85.8 (89.7) |
| 2023 | 81.0 (91.5) | 77.4 (88.2) | 48.7 (59.7) | 46.9 (59.7) | 88.0 (91.7) | 86.5 (90.0) |
| 2024, five months | 81.3 (92.5) | 77.6 (90.8) | 53.6 (66.2) | 52.1 (64.7) | 89.2 (93.4) | 86.0 (90.7) |

**Names with four of the seven**: 330.0 / 244.0 a month (347.5 / 256.9 before), 267 / 198 in the thinnest month (282 / 214). All seven are
there for 18.1% / 21.1% of the names that are not financial (25.0% / 29.2%).

## What took the lost values

WS02-NOA lost 5,047 / 4,118 and WS02-ACCR 5,452 / 4,521. **None was gained and none is left without a rule.** One value can have lost two lines. Each
line held back counts once, under the first rule in the table that is so (`coverage_change.py` has the method).

| Entry and line | Values | A tag that names the line | Last year's balance | Interest cost | A total or another part alone | A year before filed again; whose filings |
|---|---|---|---|---|---|---|
| NOA, long_term_debt | 2,078 / 2,464 | 1,019 / 1,280 | 35 / 68 | 784 / 784 | 231 / 330 | 0; 9 / 2 |
| NOA, short_term_investments | 2,185 / 1,085 | 1,853 / 903 | 169 / 101 | | 154 / 79 | 0; 9 / 2 |
| NOA, minority_interest | 1,110 / 853 | 645 / 335 | 71 / 57 | | 385 / 459 | 0; 9 / 2 |
| ACCR, short_term_borrowings | 4,151 / 3,782 | 1,781 / 1,196 | 107 / 89 | 968 / 1,290 | 1,271 / 1,205 | 24 / 0; 0 / 2 |
| ACCR, debt_due_in_a_year | 1,779 / 2,125 | 612 / 505 | 157 / 114 | 693 / 1,043 | 262 / 396 | 55 / 65; 0 / 2 |
| ACCR, short_term_investments | 1,285 / 803 | 1,067 / 676 | 114 / 70 | | 75 / 52 | 20 / 3; 9 / 2 |

The other lines (assets, cash, current assets, current liabilities, the one line of current debt) lost a year before filed again: 21 / 20 times in NOA and 381 / 223 in ACCR.

**How many values rest on the second kind of tag alone** (every line they lost does):

| | Of all lines | Of debt lines only: a total of debt, or a tag for another part of debt |
|---|---|---|
| WS02-NOA | 728 / 865 | 225 / 327 (4.5% / 7.9% of those lost) |
| WS02-ACCR | 949 / 962 | 883 / 918 (16.2% / 20.3% of those lost) |

- The rest of WS02-NOA's are mostly minority holders' shares that can be sold back to the company, which stand outside equity (352 / 459 values). None of them was read.
- **Ten of the debt ones were read** (`SECOND_KIND_TEN.md`), five of each entry, by a rule committed before the draw. NOA: one zero was right, four are not settled, and in three of
  those the last year-end shows debt due later. ACCR: four were right, one is not settled.
- In the four of ACCR the figure that held the zero back was the other line's own, to the dollar. **That is so for 295 / 233 of its values**; with them back
  it would cover 42.9% / 43.9%.

## Decided (the owner, 24 Dec 2026, before any result)

> Accept both
> WS02-ACCR stays, the lab's tag rule stays; WS02-GPA is next to run

The two, as they were proposed:

1. **WS02-ACCR stays and runs as registered, with its coverage said.** It now covers less than half of the companies that are not financial, which was the list's own limit for
   proposing an idea (`CANDIDATES.md`; OPA was left out at 47.0%). For: the rule for leaving the combination is "enough values", which it passes with 20 names in every month; what it lost
   were zeros that nobody could vouch for; no result has been seen. Against: by the limit it would not be proposed today, and it speaks of about four companies in ten. Once
   the first entry has run it is not taken out for any reason.
2. **The lab's rule on other tags stays as it is.** It takes some good values from WS02-ACCR, but the part that can be shown to be good is under a point of coverage. It would cost a change to
   the lab, the tables made again and all their checks. For WS02-NOA's debt the rule looks right.

## What comes next

1. The findings report, `research/findings/ws_02.md`, in the template of `PROGRAM.md` Section 8, with its tests. It owes what `FINDINGS_OWES.md` lists.
2. Then the red team's review of it, by another session (`PROGRAM.md` Section 11.3).
3. The FDR step is the lead's, across the program.

No entry is run again, and none is registered because of what these show.

## The checks before the runs, on the new tables

| What | Result |
|---|---|
| `features_match_*.json` | Every value of all eight matches; equal inputs give equal values |
| `enough_values_*.json` | 20 names in 101 of 101 months for all eight, both indexes |
| The check's `compare_*.json` | Every value both versions have is equal. The checker's version, written before rules 14, 15 and 19, has 2,810 / 2,863 values that the workstream's has not, and lacks 200 / 114 that it has |
| The check's `what_is_read_*.json` | Its three rules hold. A cause on every difference. A line read as nil with a figure a year before in the table: none (283 / 219 before) |
| The check's `zero_readings_*.json` | None left under the tags it looks for, but CTLT, March to May 2024: that figure was filed for a day not yet over, and the zero is right |

## For the lead

1. The hook took 334 s and 306 s at the two tries at the merge, over the line of five minutes, with one session working: a merge runs WS-06's tests too. The other full runs took 231 to 262 s.
2. **A result file in `research/reviews/ws_XX/results/` makes the hook run everything**: `research/lab/hook_set.py` counts only a workstream's own `results/` as run files.
3. One test of the check's described the lab before rule 19 and was put right in the merge commit (`tests/research/ws_02/test_review_what_is_read.py`).
4. The registry's coverage figures are of the tables before. They are part of registered text and stay; the findings report gives the new ones.

**Times and memory.** A run of one entry in one index took 7 min 24 s to 11 min 45 s, with nothing beside it. `features_match` 2 min an index, one at a time. `enough_values` 8 min, both side by side. `coverage_change` 3 min an index. The check's scripts 6 to 9 min each, three side by side.

## Starter prompt for the next session

> You are the session for WS-02: quality and profitability, part 5: the findings report. Follow research/RULES.md. Work in .claude/worktrees/ws-02-quality, on its branch, with
> RESEARCH_DATA_ROOT set to the main folder's research/data. Read RULES.md, WS-02's section of research/HANDOFF.md, research/workstreams/ws_02/HANDOFF.md with the last entry of LOG.md,
> FINDINGS_OWES.md, and PROGRAM.md Section 8. All eight entries are run and recorded: run none again and register none. Write research/findings/ws_02.md in the template, with its tests
> in tests/research/ws_02/test_findings.py, every figure held to its result file, and everything FINDINGS_OWES.md lists. A row with no verdict is not cited as evidence. Write neutrally,
> with no names. Commit and stop. No push.
