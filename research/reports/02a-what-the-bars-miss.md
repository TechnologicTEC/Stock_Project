# What the bars would miss

23 Dec 2026. The method is the text of
`research/workstreams/phase_2/bars_power.py`, committed at `789cc53` before it
was run. Every figure is in `research/workstreams/phase_2/results/bars_power.json`.
Recorded figures alone were read, and no new return. **No bar is changed.**

Corrected on 24 Dec 2026 after the review of WS-06, which made the figures again
another way (`research/reviews/ws_06_review.md`, issue 11 and part 6): three cells of
the last table that were one off in the last digit, the range beside "23%", and what is
known of why the two columns differ. The main table came back.

## Bottom line

- **A real signal of the size the papers find would mostly be missed.** At a
  true IC of 0.03, Tier A's bars are cleared 31% of the time if months are
  independent, and 23% to 26% by the recorded months themselves, as the length of
  the block of months goes (the table below uses blocks of six). Tier B's: 7% and 4%.
- At 0.02 it is 14% and 9% for Tier A, 2% and 1% for Tier B.
- At 0.05 Tier A's bars catch about three in four, Tier B's about one in three.
- So "not shown" on one entry says little about a true IC of 0.03 or less. It
  does say something about 0.05 at Tier A.

## The table

The middle one of WS-06's 13 entries, with the lowest and the highest. "By
formula" takes months as independent. "By the recorded months" resamples the
entries' own months in blocks of six.

| True IC | Tier A, by formula | Tier A, by the recorded months | Tier B, by formula | Tier B, by the recorded months |
|---|---|---|---|---|
| 0.01 | 5.0% (3.6 to 6.4) | 1.7% (0.3 to 8.5) | 0.5% (0.4 to 0.8) | 0.1% (0.0 to 1.7) |
| 0.02 | 14.0% (7.4 to 21.9) | 8.7% (1.9 to 18.7) | 2.0% (1.0 to 4.3) | 0.8% (0.1 to 4.4) |
| 0.03 | 30.8% (13.8 to 48.7) | 22.9% (7.9 to 48.7) | 6.9% (2.4 to 16.3) | 3.6% (0.3 to 11.0) |
| 0.05 | 73.9% (35.0 to 92.8) | 74.4% (36.5 to 98.0) | 36.6% (10.1 to 68.7) | 30.6% (7.7 to 75.5) |

What is missed is the rest: at 0.03, 69% to 77% at Tier A and 93% to 96% at
Tier B.

**Why two columns.** The method said that if the check moved a middle figure by
more than 5 points, both are given. It did, by up to 7.9 points (0.03, Tier A).
In 8 of the 13 entries a good month is followed a little more often by a bad
one, which is one likely reason. The review of WS-06 tested it and supports it:
months drawn one at a time, which drops their order, give back the formula's figure
(31.0% against 30.8% at 0.03, Tier A).

**The control.** With a true IC of 0, Tier A's bars are cleared on the predicted
side 1.4% of the time by formula and 0.4% by the recorded months.

## The rest of each tier's rule costs little more

The signs in both splits and the S&P 400's part were put in as well. The true IC
is taken as the same in both indexes.

| True IC | Tier A's bars, then with the signs and the S&P 400 | Tier B's bars, then with the signs and the S&P 400 |
|---|---|---|
| 0.03 | 30.6%, then 29.5% | 7.2%, then 6.9% |
| 0.05 | 74.1%, then 72.8% | 36.5%, then 36.2% |

These are drawn months, so the first figure differs a little from the formula's.
The two indexes move together (their months correlate at 0.73 to 0.93), so the
S&P 400 rarely disagrees. The incremental row is not in these figures.

## The FDR step can ask for more than Tier A's bar

Among 54 tests, an entry that stands alone needs a p of 0.10 / 54, a t of about
3.2. That is Tier B's level. So a lone Tier A entry at a true IC of 0.03 gets
through both 7.8% of the time, not 30.8%, and at 0.05, 38.4%. Other discoveries
beside it make the step easier, and every further test makes it a little harder.
This is a best case: the step also reads the noise share, which was not used.

## What an entry needs

| | A 50% chance | An 80% chance |
|---|---|---|
| Tier A | true IC 0.039 (0.030 to 0.061) | 0.054 (0.042 to 0.085) |
| Tier B | 0.056 (0.043 to 0.087) | 0.071 (0.055 to 0.111) |

## A calmer signal is seen sooner

WS-06's entries are price signals, and their monthly ICs jump: a spread of 0.171
in the middle (0.132 to 0.263). The existing score's recorded spreads for 2016 to
August 2021 are used here at 101 months. Only the spread is taken from them:
whether they predict is settled elsewhere.

| Spread like the existing score's | Spread | Tier A at 0.02 | Tier A at 0.03 | Tier B at 0.03 | True IC for 80%, Tier A / Tier B |
|---|---|---|---|---|---|
| profitability | 0.118 | 31% | 63% | 28% | 0.036 / 0.047 |
| the composite | 0.125 | 27% | 58% | 23% | 0.038 / 0.050 |
| growth | 0.142 | 21% | 46% | 15% | 0.044 / 0.057 |
| valuation | 0.169 | 15% | 33% | 9% | 0.052 / 0.068 |
| momentum | 0.205 | 11% | 23% | 5% | 0.063 / 0.082 |

So features from company filings may be seen about twice as often as WS-06's at
the same true IC, if they are as calm as profitability is. That is a reason to
expect more from them, not a finding about them.

## What this cannot say

- What the true ICs are. The table answers "if it were 0.03".
- The spread of a signal that works is taken to be that of these entries, none of
  which is shown to work.
- The noise bars are these 13 entries'. Another feature's differ a little.
- The months are the ones there are. More months, or a calmer signal, are the two
  things that raise these chances without moving a bar.
