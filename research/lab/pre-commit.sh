#!/bin/sh
# Blocks a commit unless every research test it runs passes (the owner, 12 Dec 2026). THE HOOK IS THE CHECK (his word, 12 Dec
# 2026, session 3): it is never bypassed (no --no-verify), and there is no second run by hand just before a commit. When
# the run fails it prints, last on the screen, every line that starts FAILED or ERROR and then pytest's last line.
#
# WHICH TESTS (the owner, 23 Dec 2026, his ruling 16b on WS-06's places): "A commit that changes only run files, registry
# results or notes runs a short set in the hook: the registry check, the scans, the clock and the words. Any code change,
# and the last commit of a session, runs all of it." research/lab/hook_set.py decides, and says all of it in any doubt; a
# branch that lacks that file runs all of it. RESEARCH_HOOK=all asks for all of it. Since 24 Dec 2026 it also names a
# findings report's own tests beside the short set, and hands pytest an --ignore= for each closed workstream whose tests
# read nothing the commit changes (the owner, that day).
#
# This file is the text of the hook. It is copied to the main folder's .git/hooks/pre-commit by hand, on the owner's word.
# Does nothing on a branch that has no research tests.
top="$(git rev-parse --show-toplevel)" || exit 1
[ -d "$top/tests/research" ] || exit 0
cd "$top" || exit 1
# Asked BEFORE git's variables are cleared: with "git commit -a" the commit's files are in the index they name.
tests="tests/research"
if [ -f research/lab/hook_set.py ]; then
  picked="$(python research/lab/hook_set.py)" && [ -n "$picked" ] && tests="$picked"
fi
# Some research tests make small git repositories of their own. Inside a hook git's own variables point at
# THIS repository, so they are cleared before the tests start.
unset $(git rev-parse --local-env-vars)
log="$(mktemp)" || exit 1
# Four workers since 14 Dec 2026 (the owner's ruling on report 01a, H1): -n auto starts 22 on this PC and once ran out of memory
# at collection (WinError 1450).
python -m pytest $tests -q -rfE -n 4 -p no:cacheprovider > "$log" 2>&1
status=$?
cat "$log"
if [ $status -ne 0 ]; then
  echo "pre-commit: the research tests did not all pass, or could not run (pytest's exit was $status). Commit blocked."
  echo "pre-commit: every line that starts FAILED or ERROR, then pytest's last line:"
  grep -E '^(FAILED|ERROR)' "$log"
  tail -n 1 "$log"
  rm -f "$log"
  exit 1
fi
rm -f "$log"
