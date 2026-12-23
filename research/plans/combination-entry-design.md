# A design: one extra entry for each new workstream, the equal-weight combination of its entries

Written 23 Dec 2026. **Approved that night, with one change: which members are in
is settled before the first entry runs. Built on 24 Dec 2026, with two rules added
("As built", at the end).** WS-06 gets none: its 13
results have been seen, so a combination of them could no longer be registered
before them. What it would have shown was not worked out.

## Bottom line

- Each new workstream registers one more entry, in the same commit as the others
  and before any of them runs: the plain average of all its entries' ranks.
- It is **tier B**, **one test** in the FDR step, and a blank counts for nothing
  either way.
- **Section 6 does not have to change.** The rules, the skill and the registry
  check get a few lines each.

## Why it is worth a test

One entry at a time, the bars miss most signals of the size the papers find: 69%
to 77% of the time at a true IC of 0.03 and Tier A
(`research/reports/02a-what-the-bars-miss.md`). Several weak signals of one idea,
averaged, can make a stronger one.

How much is arithmetic. If each of K signals has the same true IC, and any two
rank the stocks alike with a correlation of r, the average's IC is larger by the
root of K / (1 + (K - 1) x r):

| | 5 entries | 8 entries | 12 entries |
|---|---|---|---|
| Unlike each other (r 0.2) | 1.67 times | 1.83 times | 1.94 times |
| Half alike (r 0.5) | 1.29 | 1.33 | 1.36 |
| Near copies (r 0.8) | 1.09 | 1.10 | 1.11 |

So eight unlike signals of 0.02 would make one of about 0.037. **This helps only
if most of them are real.** Entries that are worth nothing pull the average down,
and it can come out below the best of them. It is an approximation and not a
measurement of any entry here.

## The entry

| Field | What it says |
|---|---|
| id | `WSXX-ALL` |
| combines | the ids of every other entry in the file, less any taken out by a dated line before the first run |
| definition | below, the same words in every workstream |
| tier | B |
| predicted_sign | 1, as every entry's is |
| noise_seed | its own, in the workstream's range |
| reason_for_one_index | none, unless every member has one |

**Definition.** Each month, inside the index:
1. Each entry's values are ranked over the names that have one and put on a scale
   from -0.5 (lowest) to +0.5 (highest); equal values share a rank. An entry with
   fewer than 20 names that month counts as blank for all.
2. A name's value is the sum of its ranks divided by the number of entries in the
   list, blanks included. So a blank adds nothing: the middle of the scale.
3. A name with a rank in fewer than half of the entries has no value.

"The list" is the list as it stands when the first entry runs. Where a member was
taken out before that, the divisor falls with it, and so does the half.

**Equal weight, whatever is seen.** No weight and no sign moves after the commit,
and no member after the first run. Two near copies count twice. That is known beforehand, from rankings
alone, and is a matter for the list before it is registered.

## The order of work

1. The list is settled. All its entries and `WSXX-ALL` are registered in one
   commit.
2. **Every member and the combination are built, and shown to give enough values
   in both indexes, before the first entry runs.** No return is read for it. The
   combination calls its members' own functions on the same view, so no signal is
   written twice and the harness needs no change.
3. **A member that fails there is taken out of the combination by a dated line**,
   committed before the first run. The divisor falls with it. Its own entry stays
   in the registry with the reason, and still counts.
4. The entries are run one at a time. **After the first run no member is taken out
   for any reason.** The combination goes last, so that a fault in a member shows
   before it. The order cannot change its value.

"Enough values" means at least 20 names with a value in at least half of the
window's months, in both indexes (project decision, 24 Dec 2026). Until then it was
read here as the harness's own rule: one month with at least 20 names that have a
value, and two different values among them.

| If | Then |
|---|---|
| A member is "not shown" | It stays in. That is the point |
| A member cannot be built, or gives too few values, before the first run | It is taken out by a dated line |
| A member is found faulty after the first run, or stamped "suspect" | It is not taken out. The case is ruled on, and the combination waits |
| An entry is registered later | It is not in the combination, and there is no second one |

## The points asked about

**Its tier: B.** Tier A means the exact definition is a clear or likely predictor
in Chen and Zimmermann's list. An average of a workstream's own choice of signals
is not on it, even if every member is. Two things follow. The S&P 500's headline
must clear both bars at 0.5%, and the S&P 400's both bars at 5%. The price: at a
true IC of 0.05, by formula, Tier B's bars are cleared 37% of the time and Tier
A's 74%.

**Its missing values: a blank adds nothing, with half of the entries as the
floor.**

| Way | What it does | Why not |
|---|---|---|
| Only names with every entry | Cleanest | Coverage falls to the worst overlap: the inputs of Piotroski's score alone are all there for 46% and 40% of member months |
| The average of the ranks a name has | Uses everything | A name with 4 of 8 ranks has an average that swings about 1.4 times as far, so the top fifth fills with names little is known about |
| **A blank adds nothing (chosen)** | A name needs broad support to reach the top fifth | Banks sit nearer the middle where a signal has no meaning for them. The report's coverage says how many names have a value |

This is part of the combination's own definition. No member's blank is filled in.

**The FDR step: one entry, one test.** Its p is made as every other's, from its
S&P 500 headline. It counts whether it passes or not, and `n_variants_tried` is
1. The cost is small: what a lone discovery needs goes from a p of 0.10 / 54 =
0.00185 to 0.10 / 55 = 0.00182, and with 12 workstreams' combinations to 0.10 /
66 = 0.00152. It is not independent of its members. The program's entries already
are not independent of each other, and the step is run on them as it is.

**If it passes and no member does**, the combination is what is promoted, as one
feature with its weights fixed. If members pass too, Phase 3 already checks
near-duplicates (Section 10, step 2). WS-14 is untouched: it combines promoted
factors, across workstreams, in Phase 3.

**Its reasons.** A name's value is a sum of one part for each entry, so the app
can still say which entries put it there.

## Must Section 6 change?

**Not for this version.** One entry with its own seed, tier B, one test, both
indexes, one run in each: each is what 6.4 already says.

It would have to change, with written approval, for any of these: tier A for a
combination, a bar of its own, or leaving it out of the FDR count.

**What changes elsewhere when it is built**

| Where | What |
|---|---|
| `research/RULES.md` | The rule, in five lines |
| The `evaluate-factor` skill, and its approved text | Steps 1 and 3, and the `combines` field in the template |
| `PROGRAM.md` Section 7 and prompt 11.2 | One line each. Neither is frozen |
| `research/lab/features/` | One shared function that averages ranks, so every workstream's is the same, with its tests |
| The registry check | For an id that ends in `-ALL`: `combines` names every entry of its first commit, all were registered in that commit, none had run, and the definition has not changed since. A member leaves the list only by a dated line committed before the file's first run. **Today only an entry's tier, sign and seed are held to its first commit**, so without this a member could be dropped unseen |

## The choices, decided 23 Dec 2026

1, 2 and 3 as proposed; 4 changed.

| # | Choice | Decided |
|---|---|---|
| 1 | Tier A where every member is tier A | No. It needs a change to Section 6, and a mix chosen here is not a published signal |
| 2 | What a blank counts for | Nothing either way, with half of the entries as the floor |
| 3 | Entries registered after the first batch | Left out, with no second combination |
| 4 | A member that cannot be run | Settled before any result: taken out by a dated line before the first run, and never after it. A fault found later is ruled on, and the combination waits |

## As built, 24 Dec 2026

| Part | Where |
|---|---|
| The average, one shared function, and the definition's words | `research/lab/features/combination.py` |
| "Enough values", shown for each member and the combination, one index a run | `research/lab/enough_values.py` |
| The registry check | `combination_problems` in `research/lab/registry.py` |
| How a workstream writes and runs it | The `evaluate-factor` skill, "The combination entry" |

**Two rules were added on the go to build**: what "enough values" means (above), and
that the average is rounded to 12 decimals before it is ranked. Without the second,
0.1 + 0.2 + 0.3 and 0.3 + 0.2 + 0.1 differ in their last digit, and two names with
equal totals would be ranked apart.

**What the check does beyond the table above**, each from this design's own words:
it holds the entry to tier B, to one test, and to a reason for one index only where
every member has one; it holds the definition to the lab's words; it reads the list
from the commit each run was made from, so that a member dropped between a run and the
commit of its files is seen; and it holds the combination's report to the list.

**What it does not do.** It does not ask a workstream for a combination: a file with
none passes. It does not check that `enough_values` was run, nor that the combination
ran last: the skill says both, and the order of the commits shows them.
