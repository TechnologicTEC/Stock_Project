# `prod_bars_compare_run1.json` is NOT TO BE USED

Marked on 7 Dec 2026 on the owner's word.

The run that wrote it (commit `066bf82`, 10:17pm NZ on 7 Dec 2026) asked the
engine for bars without naming a price source. The engine fell back to Yahoo
Finance and fetched Q, SKYD, CR and SW. So everything the file calls
"scratch" is Yahoo's bars, not the bars Phase 0 scored on, and its line
"what_p1_g1_hands_the_engine" rests on that.

What in it is still true: its "production" figures, which are the rows
`prod_bars_read.json` records (read through `prod_read`).

The file is kept because a run's result is never thrown away. Nothing may
cite it. The comparison was made again without any engine price call: see
`prod_bars_compare.json`.
