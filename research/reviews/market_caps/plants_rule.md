# The planted faults: what is planted, on which names, and what counts as caught

Written and committed before any fault is planted and before the names are drawn. No file of the lab's is
changed: each fault is planted in a copy, in memory, of what the lab's own code is handed, and the lab's own
functions are then run on it (`research.lab.market_cap.counts_from`, `accepted_counts` and `v1_on_day`,
`research.lab.universe.row`, `research.lab.share_classes.count_on`, `research.lab.prices.own_bars` and
`share_splits`). No call is made, no return is read and no entry is run.

## The names

`random.Random(20261226)`. From the S&P 500's keys, sorted, that have no class ruling, one company number in
every member month, a market cap in the lab's table in every member month of January 2018 to December 2023,
and at least one count under each of the two sources filed in 2019: 12 are drawn. For plant B3, three more
are drawn with the same generator, after the 12, from the keys ruled "add the classes up" that have a market
cap in every member month of the same six years.

## The control

For each name the lab's own functions are first run on what is on disk, unchanged. Every member month of the
six years must give the market cap of the universe table on disk, within 1e-9 of it. A name that does not is
reported and takes no part: a refusal proves nothing unless the honest version gets through.

## Where a fault is planted

For a name, F0 is its first filing of 2020 that holds a cover-page count, F1 the next filing after it that
holds one, and S the eleventh trading day after the day F0's cover count describes.

| Plant | The fault | What is planted |
|---|---|---|
| A1 | another scale, once | F0's cover count x 1,000; the balance sheet's as filed |
| A2 | another scale, both sources | F0's cover count and the balance sheet's count of the same filing x 1,000 |
| A3 | another scale, repeated | F0's and F1's cover counts x 1,000; the balance sheet's as filed |
| A4 | another scale, repeated, no second source | as A3, with the balance sheet's tag taken out of the whole file |
| A5 | another scale, down | F0's cover count / 1,000 |
| A6 | another scale, under 2 times | F0's cover count x 1.9 |
| A7 | the whole file at another scale | every count of both sources x 1,000 |
| B1 | one class counted | every cover count from F0 on x 0.6 |
| B2 | a class counted twice | every cover count from F0 on x 1.4 |
| B3 | a class ruling missing | the name's ruling taken out, so that its ordinary count is used |
| C1 | a two-for-one split, rightly handled (a control) | closes as traded halved from S on; (S, 2) in the split list; every count that describes S or later x 2 |
| C2 | a split the list lacks | as C1, with (S, 2) left out of the split list |
| C3 | a count restated for a split before it was filed | as C1, with S moved to the trading day before F0 was filed and F0's count x 2 |
| C4 | a count restated before the split takes effect | as C1, with S moved to the fifth trading day after F0 was filed and F0's count x 2 |
| C5 | a count not restated after the split | as C1, with F1's count left as filed |
| D1 | known too early | F1's rows dated as filed the day after F0 |
| D2 | very old | every count filed after F0 taken out |
| D3 | a count dated ahead | the day F0's cover count describes moved one year on |
| D4 | one day filed twice | F0's cover count filed again at F1's filing day at twice the value |
| E1 | another company's file | the next drawn name's facts in place of the name's own |
| E2 | another company's counts from a day on | the next drawn name's rows in place of the name's own, for every filing from F0 on |
| E3 | another company's bars from a day on | the next drawn name's bars in place of the name's own, from S on |
| F1 | the close of the wrong day | every bar's close replaced by the next bar's |
| F2 | a close adjusted for a later split | as C1, with the closes before S halved too (the split-adjusted close in place of the close as traded) |
| F3 | an old close | the bars of the 9 trading days before an as-of day taken out; and the same with 12 |

## What is counted

For each plant and name, over the member months of the six years, against the honest figure of the control:

- **not at work**: the lab's figure is the honest one (within 1e-9) because the fault does not reach the month;
- **caught, no market cap**: the lab gives none where the honest run gives one, and the row says why;
- **caught, held**: the fault reaches the month and the lab still gives the honest figure (a count held
  pending, a split seen to be in the count already);
- **let through**: the lab gives a market cap that is not the honest one, and nothing in the row says so.
  With the ratio to the honest figure: the smallest, the median and the largest.

A month is "reached" by a fault when the planted row is public on its as-of day and no later count of the
same source has taken its place as filed. For each plant the result gives the four counts, the reasons the
lab gave, and the number of member months let through before an honest count takes over. A plant with no
month reached on a name is reported as not planted there.
