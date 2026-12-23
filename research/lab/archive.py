"""
Moving settled records into an archive file (the owner, 11 Dec 2026: move the
entries dated before 10 Dec out of LOG.md and CHANGELOG.md, and the settled
blocks of WS00-H2016 out of ws-00.yaml; "Nothing is deleted").

These functions cut a text into pieces. They change no character of a piece:
what is moved and what is left always join back to the original. Read a file
with newline="" before handing it over, so its line endings come through as
they are.

  split_sections       a record headed "## <date> ..." a section (the log,
                       the changelog): the header, the sections dated before
                       a day, and the rest.
  take_blocks          one entry of a registry file: its blocks that are not
                       kept, taken out line for line.
  insert_before_block  put text in before one block of one entry.
"""
from __future__ import annotations

import re
from datetime import date

_HEADING = re.compile(r"^## ")
_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?!\d)")
_BLOCK = re.compile(r"^    ([A-Za-z_0-9-]+):")          # a block of an entry: a key four spaces in


def split_sections(text: str, keep_from: date) -> tuple[str, str, str]:
    """(header, moved, kept): the text before the first "## " heading, the sections whose heading opens
    with a date before `keep_from`, and the sections from `keep_from` on. header + moved + kept is the
    text. A heading that opens with no date, or an older section after a newer one, is an error: nothing
    is reordered."""
    lines = text.splitlines(keepends=True)
    starts = [n for n, line in enumerate(lines) if _HEADING.match(line)]
    if not starts:
        raise ValueError("no section: the text has no '## ' heading")
    days = []
    for n in starts:
        opens = _ISO.match(lines[n][3:].lstrip())
        if not opens:
            raise ValueError(f"line {n + 1}: the heading opens with no date: {lines[n].strip()[:80]!r}")
        days.append(date(int(opens.group(1)), int(opens.group(2)), int(opens.group(3))))
    first_kept = next((place for place, day in enumerate(days) if day >= keep_from), len(days))
    late = [(starts[place], day) for place, day in enumerate(days) if place > first_kept and day < keep_from]
    if late:
        n, day = late[0]
        raise ValueError(f"line {n + 1}: a section dated {day.isoformat()} comes after one dated {keep_from.isoformat()} or later")
    cut = starts[first_kept] if first_kept < len(days) else len(lines)
    return "".join(lines[:starts[0]]), "".join(lines[starts[0]:cut]), "".join(lines[cut:])


def _entry_blocks(lines: list[str], entry_id: str) -> list[tuple[str, int, int]]:
    """[(block, its first line, the line after its last)] for the entry `entry_id`, in order. The first is
    ("id", ...), the "  - id:" line itself. A block runs to the next block; the last runs to the entry's
    end, which is the next line that is not blank and is less than four spaces in."""
    found = [n for n, line in enumerate(lines) if re.match(rf"^  - id: {re.escape(entry_id)}\s*$", line)]
    if len(found) != 1:
        raise ValueError(f"{entry_id}: {len(found)} entries with that id, not one")
    start = found[0]
    end = next((n for n in range(start + 1, len(lines)) if lines[n].strip() and not lines[n].startswith("    ")), len(lines))
    marks = [("id", start)] + [(match.group(1), n) for n in range(start + 1, end) if (match := _BLOCK.match(lines[n]))]
    return [(name, n, marks[place + 1][1] if place + 1 < len(marks) else end) for place, (name, n) in enumerate(marks)]


def take_blocks(text: str, entry_id: str, keep: set[str]) -> tuple[str, str]:
    """(what is left, what is taken): every block of the entry `entry_id` that is not named in `keep`
    is taken out, line for line and in order; its id always stays. Every line of the text is in one of
    the two and no character of it changes. An entry that is not there once, or a name in `keep` that the
    entry has no block for, is an error."""
    lines = text.splitlines(keepends=True)
    blocks = _entry_blocks(lines, entry_id)
    names = {name for name, _, _ in blocks}
    missing = sorted(set(keep) - names)
    if missing:
        raise ValueError(f"{entry_id}: no block named {', '.join(missing)}")
    taken_lines = {n for name, first, after in blocks if name != "id" and name not in keep for n in range(first, after)}
    left = "".join(line for n, line in enumerate(lines) if n not in taken_lines)
    taken = "".join(line for n, line in enumerate(lines) if n in taken_lines)
    return left, taken


def insert_before_block(text: str, entry_id: str, block: str, new: str) -> str:
    """The text with `new` put in before the block `block` of the entry `entry_id`. An entry or a block
    that is not there is an error."""
    lines = text.splitlines(keepends=True)
    at = [first for name, first, _ in _entry_blocks(lines, entry_id) if name == block]
    if len(at) != 1:
        raise ValueError(f"{entry_id}: {len(at)} blocks named {block}, not one")
    return "".join(lines[:at[0]]) + new + "".join(lines[at[0]:])
