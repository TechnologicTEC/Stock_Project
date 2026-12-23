# Requests from the workstreams

A workstream pulls no data and does not edit the harness. When it needs
either, it writes a request here. The rule is `research/PROGRAM.md` Section 9;
this page only says how.

**One file a request**, `ws_XX_<what it asks for>.md`, committed on the
workstream's branch and named to the owner.

**Every request says** what is needed, and for which registry entry or
hypothesis.

- **For data**, also: the source, the names and dates, the day each value
  became public, whether it is free, and the number of calls if that can be
  counted.
- **For the harness**, also: what it does now, and what it should do.

**What happens next.** The owner says yes or no. For data, the lead shows him a dry
run with the count of calls, then pulls, one pull at a time. The answer reaches
`main` by pull request, and the workstream merges `main` into its branch.

**These need no request** (the owner, 23 Dec 2026): SIC codes and SPY's closes. They
are ready made: `settings.lab_tables("sic_codes", "spy_closes")`. What a
feature is handed, and what it is not, is the table in the `evaluate-factor`
skill.
