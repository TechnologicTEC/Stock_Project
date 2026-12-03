"""Install the pre-push check as this repository's git hook.

Git hooks are not part of a commit: they live in the repository's own `.git`
folder on one PC. Installing copies the check there, so it runs before every
push, from every branch and every working copy, whichever branch is checked
out. Run it again after the check changes.

    python scripts/install_pre_push_hook.py            # install or update
    python scripts/install_pre_push_hook.py --status   # is it installed, and is it this version?

It will not replace a pre-push hook it did not write unless told to (--force).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK = HERE / "pre_push_check.py"
MARK = "Installed by scripts/install_pre_push_hook.py"
WRAPPER = f"""#!/bin/sh
# {MARK}.
# Blocks a push that would add a secret or personal data to the public repository.
# If python cannot be started the push is blocked too: failing closed is the point.
hooks="$(git rev-parse --git-path hooks)"
exec python "$hooks/pre_push_check.py" "$@"
"""


def unix_text(data: bytes) -> bytes:
    """The same text with Unix line endings. Git may check a file out with
    Windows ones, and the copy in the hooks folder must not depend on that."""
    return data.replace(bytes([13, 10]), bytes([10]))


def same_text(one: bytes, other: bytes) -> bool:
    return unix_text(one) == unix_text(other)


def hooks_folder() -> Path:
    out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-path", "hooks"],
                         cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
    return Path(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install the pre-push check as a git hook.")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--force", action="store_true", help="replace a pre-push hook this did not write")
    args = parser.parse_args(argv)

    hooks = hooks_folder()
    hook, copy = hooks / "pre-push", hooks / "pre_push_check.py"
    ours = hook.exists() and MARK in hook.read_text(encoding="utf-8", errors="replace")
    current = copy.exists() and same_text(copy.read_bytes(), CHECK.read_bytes())

    if args.status:
        print(f"hook folder: {hooks}")
        print(f"pre-push hook installed: {'yes' if ours else 'NO'}")
        print(f"its check is this version: {'yes' if current else 'NO'}")
        return 0 if ours and current else 1

    if hook.exists() and not ours and not args.force:
        print(f"{hook} exists and was not written by this script. Nothing was changed. Use --force to replace it.")
        return 1
    hooks.mkdir(parents=True, exist_ok=True)
    copy.write_bytes(unix_text(CHECK.read_bytes()))
    hook.write_text(WRAPPER, encoding="utf-8", newline=chr(10))
    hook.chmod(0o755)
    print(f"Installed: {hook}")
    print("It runs before every push, from every branch and working copy of this repository on this PC.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
