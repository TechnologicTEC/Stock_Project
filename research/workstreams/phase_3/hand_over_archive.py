"""
THE HAND-OVER SHORTENED (30 Dec 2026). The opening and fifteen sections of research/HANDOFF.md, as commit 2c9844d has it,
moved word for word to research/archive/closing-handoff.md. Three sections stay: the open points, the known limits and the
lead's notes. A new opening, written by hand, is handed over as a file. NOTHING IS REWORDED BY THIS SCRIPT: it cuts the
old text at its "## " headings, checks that every line of it is in one of the two places, and stops if one is not.

It is run once, on a hand-over that is still the commit's own, and is a record after that. It follows Phase 1's
housekeeping_archive.py. No return is read and nothing is computed.

    (from the working copy's top) python -m research.workstreams.phase_3.hand_over_archive <the file of the new opening>
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HAND_OVER = REPO / "research" / "HANDOFF.md"
ARCHIVE = REPO / "research" / "archive" / "closing-handoff.md"
COMMIT = "2c9844d"
KEPT = ("Open points for the lead", "Known limits that stand", "For the lead")
HEAD = """# The hand-over as the search closed (superseded on 30 Dec 2026; kept for its detail)

**Everything below is as `research/HANDOFF.md` held it at `2c9844d`, moved here word for word on 30 Dec 2026** so that the hand-over holds only what a later session needs. It is that file's opening and fifteen of its eighteen sections, in their order. The other three, the open points, the known limits and the lead's notes, stay there.
"Above", "below", "next" and "the top" in it mean that file as it stood. What it says is still to do for the closing report is done: `research/reports/03-closing.md`. Where this and `HANDOFF.md`, the registry, `LOG.md` or `CHANGELOG.md` disagree, they win. It is a record: it is not added to and not reworded.

**If a ruling opens the search again**, start with "Where you start", "What you start from", "How a new feature is run", "The scans that read your code" and, for the filed figures, the last section.

---

"""


def cut(text: str) -> tuple[str, dict]:
    """(what stands before the first section, {heading: its section, the heading's line included})."""
    parts = text.split("\n## ")
    sections = {part.partition("\n")[0]: "## " + part + "\n" for part in parts[1:]}
    if len(sections) != len(parts) - 1:
        raise ValueError("two sections have one heading")
    sections[list(sections)[-1]] = sections[list(sections)[-1]][:-1]                       # the last had no "\n## " after it
    return parts[0] + "\n", sections


def split(text: str) -> tuple[str, str]:
    """(what moves, what stays), both word for word and in order; an error if a line is in neither or a heading is not there."""
    opening, sections = cut(text)
    if [name for name in KEPT if name not in sections]:
        raise ValueError(f"no section named {[name for name in KEPT if name not in sections]}")
    moved = opening + "".join(part for name, part in sections.items() if name not in KEPT)
    stays = "".join(part for name, part in sections.items() if name in KEPT)
    if opening + "".join(sections.values()) != text or sorted((moved + stays).splitlines()) != sorted(text.splitlines()):
        raise ValueError("the two parts together are not the text")
    return moved, stays


def main() -> None:
    from research.lab import registry
    from research.lab.pull import no_network

    with no_network():
        code, old = registry._git(REPO, "show", f"{COMMIT}:research/HANDOFF.md")
        now = HAND_OVER.read_text(encoding="utf-8")
        if code != 0 or old.strip() != now.strip():
            sys.exit(f"HANDOFF.md is not {COMMIT}'s: nothing is moved")
        if ARCHIVE.exists():
            sys.exit(f"{ARCHIVE.name} is already there: nothing is moved")
        moved, stays = split(now)
        opening = Path(sys.argv[1]).read_text(encoding="utf-8")
        ARCHIVE.write_text(HEAD + moved, encoding="utf-8", newline="\n")
        HAND_OVER.write_text(opening.rstrip("\n") + "\n\n" + stays, encoding="utf-8", newline="\n")
    print(f"moved {len(moved.splitlines())} lines, kept {len(stays.splitlines())} of {len(now.splitlines())}")


if __name__ == "__main__":
    main()
