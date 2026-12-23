"""The usage check: where the tokens of the lead sessions went (the owner, 13 Dec 2026).

It measures; it changes nothing. It reads Claude Code's session transcripts (one JSONL file a session) from a folder
named on the command line, and for each session it says how many tokens went on:

  - the starter reading: the starter prompt, and every file read or search sent before, or in the same model call
    as, the first command that runs pytest (the session's first check);
  - each file read with the Read tool (how often, whole or in part);
  - command output, by kind: the hook (a command that runs `git commit`), pytest, git, gh, scripts, python -c,
    reading files through the shell, and the rest. A command is given the first kind it matches, in that order, so
    a command that does two things is booked whole under one;
  - subagent reports and background notifications, which reach the model as "queued commands" beside the owner's own;
  - result JSON files read (a file under a `results` folder ending .json, by the Read tool or named in a command);
  - what the model wrote: edits and writes by file, commands, text to the owner, thinking;

and how full its context was when it ended.

HOW A TOKEN IS MEASURED. Every model call in a transcript carries the API's own count of what it read
(`input_tokens + cache_creation_input_tokens + cache_read_input_tokens`: the context of that call) and of what it
wrote (`output_tokens`, with `thinking_tokens` among them). Between two calls the context grows by what the earlier
call wrote and by what came in after it: tool results, the owner's messages, attachments. So the growth between two calls,
less the earlier call's output, is the measured size of what came in, and it is split over the pieces that came in by
their share of characters. The output is split the same way over what the call wrote, with its thinking tokens given
to thinking. The first call's context holds what the transcript does not (the system prompt and the tool list): its
known pieces get the session's measured characters a token, and the rest is named "fixed start, not in the
transcript". A step where the context shrank (a clear) is not split: it is counted and named.

"Carried" is how often a piece was read again: its tokens times the calls that followed it in the same context.

THE FORMAT IS INTERNAL TO CLAUDE CODE AND CAN CHANGE. The script reads only the line types, blocks, tools and fields
written below. Every line type, block, tool or missing field it does not know is counted under "NOT READ" and never
guessed at. A line that is not JSON is counted, not skipped silently.

Run it from the working copy's top folder:

    python research/workstreams/phase-1/usage_check.py <transcript folder> --session morning=0123abcd ...
        [--out <a new JSON file outside the repository>]

The folder is given on the command line: no computer's path is in this file. `--session LABEL=PREFIX` picks a
transcript by the start of its file name (give it again for each); with none, every transcript in the folder is
read. `--out` writes the full measurement, every table, to a NEW file through the results door (it refuses a file
that is there). The screen gets a summary. It makes no call: it runs inside `pull.no_network()`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import argparse  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402
from datetime import datetime  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

from research.lab import pull, results  # noqa: E402

NZ = ZoneInfo("Pacific/Auckland")

# Line types that are Claude Code's own bookkeeping and never part of what the model reads. Read and set aside.
BOOKKEEPING = {
    "api-request", "api-request-blob", "api-request-route", "api-request-shape", "data-flow-records", "last-prompt",
    "custom-title", "agent-name", "atis-latch", "relocated", "file-history-delta", "file-history-snapshot",
    "queue-operation", "tools-used", "cost-state", "derived-from", "mode", "summary",
}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
SEARCH_TOOLS = {"Grep", "Glob"}
AGENT_TOOLS = {"Agent", "Task"}
BACKGROUND_TOOLS = {"TaskOutput", "BashOutput"}
WEB_TOOLS = {"WebSearch", "WebFetch"}
OTHER_KNOWN_TOOLS = {"ToolSearch", "Skill", "AskUserQuestion", "TodoWrite", "SendUserFile"}   # and every mcp__ tool
KNOWN_TOOLS = EDIT_TOOLS | SHELL_TOOLS | SEARCH_TOOLS | AGENT_TOOLS | BACKGROUND_TOOLS | WEB_TOOLS | {"Read"} | OTHER_KNOWN_TOOLS

RESULT_JSON = re.compile(r"results[\\/][^\\/\s'\"]+\.json", re.IGNORECASE)
SHELL_READ = re.compile(r"(^|[\s;|&(])(cat|head|tail|sed\s+-n|Get-Content|gc|Select-String|grep|rg|wc|type|less|more)\b")
# `git commit` as a command (git's own options may come between), never `^{commit}` or `--abbrev-commit`
GIT_COMMIT = re.compile(r"(^|[\s;|&(])git(\s+-[Cc]\s+\S+|\s+--\S+)*\s+commit\b")
PYTHON_C = re.compile(r"\bpython[0-9.]*(\.exe)?((\s+-[IuBEsS]+)|(\s+-X\s+\S+))*\s+-c\b")
# what came in as a "queued command" that the owner did not type: a subagent's hand-back, or a background task's notice
HAND_BACK = re.compile(r"Subagent hand-back|<agent-message\b")
NOTIFICATION = re.compile(r"<task-notification>")
HOOK_LINE = re.compile(r"[\d,]+ (passed|failed)[^\n]*? in (?P<s>[\d.]+)s\b")       # pytest's last line, as the hook prints it
SCRIPT_RUN = re.compile(r"\bpython[0-9.]*(\.exe)?\s+(-[A-Za-z]+\s+)*(?!-c\b)(?!-m\b)[^\s|;&]+\.py\b")


@dataclass
class Piece:
    """One thing that entered the context: what it is, where it came from, its size in characters."""

    cat: str
    key: str
    chars: int
    step: int                       # the index of the first call that read it
    side: str                       # "in" (came in) or "out" (the model wrote it)
    tokens: float = 0.0
    carried: float = 0.0
    measured: bool = True           # False when its tokens are the session's characters-a-token estimate
    starter: bool = False
    extra: dict = field(default_factory=dict)


@dataclass
class Call:
    request: str
    context: int
    output: int
    thinking: int
    timestamp: str
    model: str
    cache_read: int = 0
    cache_written: int = 0


def _text_of(content) -> tuple[str, Counter]:
    """The text of a message's content, and what in it was not text (counted, not read)."""
    unread = Counter()
    if isinstance(content, str):
        return content, unread
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text") or "")
            elif isinstance(block, dict) and "type" not in block and isinstance(block.get("content"), str):
                parts.append(block["content"])          # a rendered attachment: {"content": text}
            elif isinstance(block, dict):
                parts.append(json.dumps(block, ensure_ascii=False))
                unread[f"content block '{block.get('type')}' (counted by its JSON size)"] += 1
            else:
                parts.append(str(block))
                unread["content block that is not an object (counted by its size)"] += 1
        return "".join(parts), unread
    if content is None:
        return "", unread
    unread[f"content of type {type(content).__name__} (counted by its JSON size)"] += 1
    return json.dumps(content, ensure_ascii=False), unread


def short_path(path: str, cwd: str | None) -> str:
    """A path as the repository names it, from a working copy's top folder; never a computer's folder.

    A file in a working copy under .claude/worktrees is named from that copy's top folder. A file of the main folder
    (the folder that holds .claude) is marked "(main folder)", since it may be another branch's copy of the same file.
    """
    p = (path or "").replace("\\", "/")
    base = (cwd or "").replace("\\", "/").rstrip("/")
    if p and not re.match(r"^([A-Za-z]:)?/", p) and base:
        p = base + "/" + p                       # a relative path is relative to the folder the call ran in
    m = re.search(r"/\.claude/worktrees/[^/]+/(.+)$", p)
    if m:
        return m.group(1)
    m = re.search(r"/\.claude/projects/[^/]+/(.+)$", p)
    if m:
        return "(transcript folder)/" + m.group(1)
    main = re.sub(r"/\.claude/worktrees/[^/]+$", "", base)
    if main and p.lower().startswith(main.lower() + "/"):
        return "(main folder) " + p[len(main) + 1:]
    parts = [x for x in p.split("/") if x]
    return "(outside the repository)/" + "/".join(parts[-2:]) if parts else "(no path)"


def command_kind(command: str) -> str:
    """The kind of a shell command, by the first of these it matches, in this order."""
    c = command or ""
    if GIT_COMMIT.search(c):
        return "the hook (git commit)"
    if "pytest" in c:
        return "pytest"
    if re.search(r"(^|[\s;|&(])gh\s", c):
        return "gh"
    if re.search(r"(^|[\s;|&(])git\s", c):
        return "git"
    if SCRIPT_RUN.search(c):
        return "scripts"
    if PYTHON_C.search(c):
        return "python -c"
    if SHELL_READ.search(c):
        return "reading files through the shell"
    return "other commands"


def script_name(command: str) -> str:
    m = SCRIPT_RUN.search(command or "")
    if not m:
        return ""
    return short_path(m.group(0).split()[-1], None).replace("(outside the repository)/", "")


def _nz(ts: str | None) -> str | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(NZ).strftime("%d %b %Y %I:%M%p NZ")
    except ValueError:
        return None


def read_session(path: Path) -> dict:
    """Measure one transcript. Everything it does not know is counted in `not_read`."""
    not_read: Counter = Counter()
    calls: list[Call] = []
    seen_requests: dict[str, int] = {}
    pieces: list[Piece] = []
    tool_calls: dict[str, tuple[str, dict, str | None]] = {}
    branches: Counter = Counter()
    folders: Counter = Counter()
    first_ts = last_ts = None
    first_check = None             # the index of the model call that sent the first command running pytest
    starter_prompt_seen = False
    sidechain_lines = 0

    def step() -> int:
        return len(calls)          # a piece seen now is first read by the next call

    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
            except ValueError:
                not_read["lines that are not JSON"] += 1
                continue
            kind = row.get("type")
            ts = row.get("timestamp")
            if ts:
                first_ts = first_ts or ts
                last_ts = ts
            if kind in BOOKKEEPING:
                continue
            if row.get("isSidechain"):
                sidechain_lines += 1
                continue
            if row.get("gitBranch"):
                branches[row["gitBranch"]] += 1
            if row.get("cwd"):
                m = re.search(r"/\.claude/worktrees/([^/]+)", row["cwd"].replace("\\", "/"))
                folders[f"working copy {m.group(1)}" if m else "(the main folder)"] += 1
            cwd = row.get("cwd")

            if kind == "assistant":
                message = row.get("message") or {}
                request = row.get("requestId") or message.get("id")
                usage = message.get("usage")
                if not request:
                    not_read["model lines with no request id"] += 1
                    continue
                if request not in seen_requests:
                    if not isinstance(usage, dict) or "input_tokens" not in usage:
                        not_read["model calls with no usage"] += 1
                        continue
                    seen_requests[request] = len(calls)
                    details = usage.get("output_tokens_details") or {}
                    if "thinking_tokens" not in details:
                        not_read["model calls with no thinking count (thinking split by characters)"] += 1
                    calls.append(Call(
                        request=request,
                        context=int(usage.get("input_tokens") or 0) + int(usage.get("cache_creation_input_tokens") or 0)
                        + int(usage.get("cache_read_input_tokens") or 0),
                        output=int(usage.get("output_tokens") or 0),
                        thinking=int(details.get("thinking_tokens") or 0),
                        timestamp=ts or "",
                        model=message.get("model") or "",
                        cache_read=int(usage.get("cache_read_input_tokens") or 0),
                        cache_written=int(usage.get("cache_creation_input_tokens") or 0),
                    ))
                else:
                    index = seen_requests[request]
                    if isinstance(usage, dict):        # a later line of the same call carries the final count
                        calls[index].output = max(calls[index].output, int(usage.get("output_tokens") or 0))
                        details = usage.get("output_tokens_details") or {}
                        calls[index].thinking = max(calls[index].thinking, int(details.get("thinking_tokens") or 0))
                index = seen_requests[request]
                content = message.get("content")
                if not isinstance(content, list):
                    not_read["model lines whose content is not a list"] += 1
                    continue
                for block in content:
                    btype = block.get("type") if isinstance(block, dict) else None
                    if btype == "thinking":
                        pieces.append(Piece("model: thinking", "thinking", len(block.get("thinking") or ""), index + 1, "out"))
                    elif btype == "text":
                        pieces.append(Piece("model: text to the owner", "text", len(block.get("text") or ""), index + 1, "out"))
                    elif btype == "tool_use":
                        name = block.get("name") or "?"
                        given = block.get("input") if isinstance(block.get("input"), dict) else {}
                        size = len(json.dumps(given, ensure_ascii=False))
                        tool_calls[block.get("id") or f"?{number}"] = (name, given, cwd, index)
                        if name in EDIT_TOOLS:
                            target = given.get("file_path") or given.get("notebook_path") or "?"
                            pieces.append(Piece("model wrote: edits and writes", short_path(target, cwd), size, index + 1, "out",
                                                extra={"tool": name}))
                        elif name in SHELL_TOOLS:
                            pieces.append(Piece("model wrote: commands", command_kind(given.get("command", "")), size, index + 1, "out"))
                        else:
                            pieces.append(Piece("model wrote: other tool calls", name, size, index + 1, "out"))
                        if name in SHELL_TOOLS and "pytest" in (given.get("command") or "") and first_check is None:
                            first_check = index      # reads sent in this same call still count as starter reading
                    else:
                        not_read[f"model block '{btype}'"] += 1
                continue

            if kind == "user":
                message = row.get("message") or {}
                content = message.get("content")
                blocks = content if isinstance(content, list) else [content]
                for block in blocks:
                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        text, unread = _text_of(block.get("content"))
                        not_read.update(unread)
                        found = tool_calls.get(block.get("tool_use_id"))
                        if not found:
                            not_read["tool results with no call seen"] += 1
                            pieces.append(Piece("tool results: no call seen", "?", len(text), step(), "in"))
                            continue
                        name, given, call_cwd, call_index = found
                        pieces.append(_result_piece(name, given, call_cwd, text, row.get("toolUseResult"), step(),
                                                    starter=first_check is None or call_index <= first_check,
                                                    not_read=not_read))
                    else:
                        text, unread = _text_of([block] if isinstance(block, dict) else block)
                        not_read.update(unread)
                        if not text:
                            continue
                        if row.get("isMeta"):
                            cat = "injected text (meta lines)"
                        elif not starter_prompt_seen:
                            cat, starter_prompt_seen = "starter prompt", True
                        else:
                            cat = "the owner's messages"
                        pieces.append(Piece(cat, cat, len(text), step(), "in", starter=(cat == "starter prompt")))
                continue

            if kind == "attachment":
                attachment = row.get("attachment") or {}
                rendered = row.get("rendered")
                if rendered is None:
                    continue                        # not rendered into the context: the attachment is a record
                text, unread = _text_of(rendered)
                not_read.update(unread)
                if attachment.get("type") == "queued_command":     # a message that waited while the model worked
                    if HAND_BACK.search(text):
                        pieces.append(Piece("subagent reports", "hand-back", len(text), step(), "in"))
                    elif NOTIFICATION.search(text):
                        pieces.append(Piece("background notifications", "notification", len(text), step(), "in"))
                    else:
                        pieces.append(Piece("the owner's messages", "typed while the model worked", len(text), step(), "in"))
                    continue
                pieces.append(Piece("attachments (reminders, hook output, listings)", attachment.get("type") or "?",
                                    len(text), step(), "in"))
                continue

            if kind == "system":
                subtype = row.get("subtype") or "?"
                if subtype == "compact_boundary":
                    not_read["compaction markers (the context was summarised)"] += 1
                else:
                    not_read[f"system lines '{subtype}' (not read as context)"] += 1
                continue

            not_read[f"line type '{kind}'"] += 1

    return _measure(path, calls, pieces, not_read, branches, folders, first_ts, last_ts, sidechain_lines)


def _result_piece(name, given, cwd, text, structured, step_index, *, starter, not_read) -> Piece:
    size = len(text)
    if name == "Read":
        target = short_path(given.get("file_path") or "?", cwd)
        part = "offset" in given or "limit" in given
        info = (structured or {}).get("file") if isinstance(structured, dict) else None
        if isinstance(info, dict) and info.get("numLines") is not None and info.get("totalLines") is not None:
            part = part or int(info["numLines"]) < int(info["totalLines"])
        elif not part:
            not_read["file reads with no line count (whole or part taken from the call)"] += 1
        return Piece("file reads (Read tool)", target, size, step_index, "in", starter=starter,
                     extra={"part": part, "result_json": bool(RESULT_JSON.search(target))})
    if name in SHELL_TOOLS:
        command = given.get("command") or ""
        kind = command_kind(command)
        hook = None
        if kind == "the hook (git commit)":
            found = list(HOOK_LINE.finditer(text))
            m = found[-1] if found else None              # the hook prints pytest's last line last
            hook ={"line": m.group(0), "seconds": float(m.group("s"))} if m else {"line": None, "seconds": None}
        return Piece("command output", kind, size, step_index, "in",
                     starter=starter and kind == "reading files through the shell",
                     extra={"script": script_name(command) if kind == "scripts" else "", "hook": hook,
                            "result_json": kind != "the hook (git commit)" and bool(RESULT_JSON.search(command))})
    if name in SEARCH_TOOLS:
        return Piece("searches (Grep, Glob)", name, size, step_index, "in", starter=starter)
    if name in AGENT_TOOLS:
        return Piece("subagent reports", given.get("description") or name, size, step_index, "in")
    if name in EDIT_TOOLS:
        return Piece("edit and write confirmations", name, size, step_index, "in")
    if name in BACKGROUND_TOOLS:
        return Piece("background output", name, size, step_index, "in")
    if name in WEB_TOOLS:
        return Piece("web", name, size, step_index, "in")
    if name not in KNOWN_TOOLS and not name.startswith("mcp__"):
        not_read[f"results of a tool not known to this script, counted by size: {name}"] += 1
    return Piece("other tool results", name, size, step_index, "in")


def _measure(path, calls, pieces, not_read, branches, folders, first_ts, last_ts, sidechain_lines) -> dict:
    by_step = defaultdict(list)
    for piece in pieces:
        by_step[piece.step].append(piece)
    clears = []
    measured_in_chars = measured_in_tokens = 0.0
    negative_in = 0
    unseen = Counter()

    for k in range(1, len(calls)):
        delta = calls[k].context - calls[k - 1].context
        here = by_step.get(k, [])
        outs = [p for p in here if p.side == "out"]
        ins = [p for p in here if p.side == "in"]
        if delta < 0:
            clears.append({"call": k, "from": calls[k - 1].context, "to": calls[k].context})
            for p in here:
                p.measured = False
            continue
        previous = calls[k - 1]
        thinking = [p for p in outs if p.cat == "model: thinking"]
        other_out = [p for p in outs if p.cat != "model: thinking"]
        rest = previous.output
        if thinking and previous.thinking:
            for p in thinking:
                p.tokens = previous.thinking / len(thinking)
            rest -= previous.thinking
        elif previous.thinking:
            unseen["thinking tokens with no thinking block seen"] += previous.thinking
            rest -= previous.thinking
        else:
            other_out += thinking
        _split(max(rest, 0), other_out, unseen, "model output with nothing seen")
        came_in = delta - previous.output
        if came_in < 0:
            negative_in += 1
            came_in = 0
        _split(came_in, ins, unseen, "context growth with nothing seen")
        measured_in_chars += sum(p.chars for p in ins)
        measured_in_tokens += came_in if ins else 0

    ratio = measured_in_chars / measured_in_tokens if measured_in_tokens else None
    fixed_start = None
    if calls:
        start = by_step.get(0, [])
        if ratio:
            for p in start:
                p.tokens, p.measured = p.chars / ratio, False
        fixed_start = calls[0].context - sum(p.tokens for p in start)
        if fixed_start < 0:
            not_read["start pieces larger than the first call (estimate too high)"] += 1
    for clear in clears:
        for p in by_step.get(clear["call"], []):
            p.tokens = p.chars / ratio if ratio else 0.0
    if pieces and len(calls) > 0:
        last_step = max(p.step for p in pieces)
        if last_step >= len(calls):
            for p in by_step.get(last_step, []):
                if p.step >= len(calls):
                    p.measured = False
                    p.tokens = p.chars / ratio if ratio else 0.0     # after the last call: never read by a call
    ends = sorted([c["call"] for c in clears]) + [len(calls)]
    for p in pieces:
        end = next(e for e in ends if e > p.step) if any(e > p.step for e in ends) else len(calls)
        p.carried = p.tokens * max(end - p.step, 0)
    if negative_in:
        not_read["steps where the context grew by less than the last output (nothing given to what came in)"] += negative_in

    return _report(path, calls, pieces, not_read, branches, folders, first_ts, last_ts, clears, ratio, fixed_start,
                   unseen, sidechain_lines)


def _split(tokens, pieces, unseen, name):
    chars = sum(p.chars for p in pieces)
    if not pieces or chars == 0:
        if tokens:
            if pieces:
                for p in pieces:
                    p.tokens = tokens / len(pieces)
            else:
                unseen[name] += tokens
        return
    for p in pieces:
        p.tokens = tokens * p.chars / chars


def _table(pieces, key, extra=None):
    rows = defaultdict(lambda: {"tokens": 0.0, "carried": 0.0, "count": 0})
    for p in pieces:
        row = rows[key(p)]
        row["tokens"] += p.tokens
        row["carried"] += p.carried
        row["count"] += 1
        if extra:
            extra(row, p)
    return sorted(({"name": k, **{x: (round(y) if isinstance(y, float) else y) for x, y in v.items()}}
                   for k, v in rows.items()), key=lambda r: -r["tokens"])


def _report(path, calls, pieces, not_read, branches, folders, first_ts, last_ts, clears, ratio, fixed_start, unseen,
            sidechain_lines) -> dict:
    def whole_or_part(row, p):
        row["whole"] = row.get("whole", 0) + (0 if p.extra.get("part") else 1)
        row["part"] = row.get("part", 0) + (1 if p.extra.get("part") else 0)

    def tool(row, p):
        row.setdefault("tools", Counter())[p.extra.get("tool", "?")] += 1

    reads = [p for p in pieces if p.cat == "file reads (Read tool)"]
    commands = [p for p in pieces if p.cat == "command output"]
    result_json = [p for p in pieces if p.extra.get("result_json")]
    wrote = [p for p in pieces if p.side == "out"]
    starter = [p for p in pieces if p.starter]
    last = calls[-1] if calls else None
    write_rows = _table([p for p in wrote if p.cat == "model wrote: edits and writes"], lambda p: p.key, tool)
    for row in write_rows:
        row["tools"] = dict(row.get("tools", {}))
    return {
        "file": path.name,
        "first": _nz(first_ts),
        "last": _nz(last_ts),
        "git_branches": dict(branches),
        "folders": dict(folders),
        "models": dict(Counter(c.model for c in calls)),
        "calls": len(calls),
        "processed_tokens": sum(c.context + c.output for c in calls),
        "cache_and_input_read": sum(c.context for c in calls),
        "of_which_cache_read": sum(c.cache_read for c in calls),
        "of_which_cache_written": sum(c.cache_written for c in calls),
        "of_which_new_input": sum(c.context - c.cache_read - c.cache_written for c in calls),
        "context_by_tenth_of_the_calls": [calls[min(len(calls) - 1, round(i * (len(calls) - 1) / 10))].context
                                          for i in range(11)] if calls else [],
        "what_if_fresh_start": what_if_fresh(calls, calls[0].context + round(sum(p.tokens for p in starter if p.step > 0)))
        if calls else [],
        "output_tokens": sum(c.output for c in calls),
        "thinking_tokens": sum(c.thinking for c in calls),
        "context_at_start": calls[0].context if calls else None,
        "fixed_start_not_in_transcript": round(fixed_start) if fixed_start is not None else None,
        "context_at_end": (last.context + last.output) if last else None,
        "context_largest": max((c.context + c.output for c in calls), default=None),
        "clears": clears,
        "characters_a_token_measured": round(ratio, 2) if ratio else None,
        "sidechain_lines_set_aside": sidechain_lines,
        "by_category": sorted(_table(pieces, lambda p: p.cat) + ([{
            "name": "fixed start: system prompt and tool list, not in the transcript",
            "tokens": round(fixed_start), "carried": round(fixed_start) * len(calls), "count": 1}]
            if fixed_start is not None else []), key=lambda r: -r["tokens"]),
        "starter_reading": {
            "tokens": round(sum(p.tokens for p in starter)),
            "carried": round(sum(p.carried for p in starter)),
            "rows": _table(starter, lambda p: f"{p.cat}: {p.key}"),
        },
        "file_reads": _table(reads, lambda p: p.key, whole_or_part),
        "commands_by_kind": _table(commands, lambda p: p.key),
        "hook_runs": {
            "commits": sum(1 for p in commands if p.extra.get("hook")),
            "with_a_pytest_line": sum(1 for p in commands if (p.extra.get("hook") or {}).get("seconds") is not None),
            "seconds": [p.extra["hook"]["seconds"] for p in commands
                        if (p.extra.get("hook") or {}).get("seconds") is not None],
        },
        "scripts": _table([p for p in commands if p.key == "scripts"], lambda p: p.extra.get("script") or "?"),
        "result_json": _table(result_json, lambda p: f"{p.cat}: {p.key}"),
        "model_wrote": _table(wrote, lambda p: p.cat),
        "model_wrote_by_file": write_rows,
        "attachments": _table([p for p in pieces if p.cat.startswith("attachments")], lambda p: p.key),
        "other_tools": _table([p for p in pieces if p.cat in ("other tool results", "model wrote: other tool calls")],
                              lambda p: f"{p.cat}: {p.key}"),
        "not_attributed": {k: round(v) for k, v in unseen.items()},
        "estimated_not_measured_tokens": round(sum(p.tokens for p in pieces if not p.measured)),
        "not_read": dict(not_read),
    }


WHAT_IF_LINES = (150_000, 250_000, 400_000)


def what_if_fresh(calls: list[Call], restart_cost: int, lines=WHAT_IF_LINES) -> list[dict]:
    """A WHAT-IF, not a measurement: the tokens the same calls would have processed had a fresh session started each
    time the context passed `line`.

    It assumes the same work in the same calls, and that a fresh session starts at `restart_cost` (the session's own
    first context plus its own starter reading, as measured) and then grows as the old one grew. A real fresh session
    also reads again some of the files it is working on, which this leaves out: the saving is an upper bound.
    """
    actual = sum(c.context + c.output for c in calls)
    out = []
    for line in lines:
        if restart_cost >= line:
            out.append({"line": line, "restarts": None, "processed": None, "saving": None, "saving_share": None,
                        "why": f"a fresh start ({restart_cost:,}) is already past the line"})
            continue
        offset, restarts, total = 0, 0, 0
        for c in calls:
            here = c.context - offset
            if here > line:
                offset = c.context - restart_cost
                here = restart_cost
                restarts += 1
            total += here + c.output
        out.append({"line": line, "restarts": restarts, "processed": total,
                    "saving": actual - total, "saving_share": round((actual - total) / actual, 3) if actual else None})
    return out


def read_subagents(folder: Path) -> dict:
    """The subagents a session started: their own transcripts, read for their calls' counts only."""
    found = sorted(folder.glob("*.jsonl")) if folder.is_dir() else []
    out = {"transcripts": len(found), "calls": 0, "processed_tokens": 0, "output_tokens": 0, "not_read": Counter()}
    for path in found:
        seen = {}
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except ValueError:
                    out["not_read"]["lines that are not JSON"] += 1
                    continue
                if row.get("type") != "assistant":
                    continue
                message = row.get("message") or {}
                usage = message.get("usage")
                request = row.get("requestId") or message.get("id")
                if not request or not isinstance(usage, dict):
                    out["not_read"]["model lines with no request id or usage"] += 1
                    continue
                total = sum(int(usage.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
                seen[request] = (total, max(seen.get(request, (0, 0))[1], int(usage.get("output_tokens") or 0)))
        out["calls"] += len(seen)
        out["processed_tokens"] += sum(a + b for a, b in seen.values())
        out["output_tokens"] += sum(b for _, b in seen.values())
    out["not_read"] = dict(out["not_read"])
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Where the tokens of Claude Code sessions went. It measures; it changes nothing.")
    parser.add_argument("folder", help="the folder of transcripts (one .jsonl a session)")
    parser.add_argument("--session", action="append", default=[], metavar="LABEL=PREFIX",
                        help="a session to read, by the start of its file name; give it again for each")
    parser.add_argument("--out", help="a NEW JSON file for the full measurement (refused if it is there)")
    args = parser.parse_args(argv)

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"not a folder: {folder}")
        return 2
    chosen = []
    if args.session:
        for item in args.session:
            label, _, prefix = item.partition("=")
            matches = sorted(folder.glob(f"{prefix}*.jsonl")) if prefix else []
            if len(matches) != 1:
                print(f"{label}: {len(matches)} transcripts start with '{prefix}': one is needed. Stopped.")
                return 2
            chosen.append((label, matches[0]))
    else:
        chosen = [(p.stem[:8], p) for p in sorted(folder.glob("*.jsonl"))]

    measured = {}
    for label, path in chosen:
        session = read_session(path)
        session["subagents"] = read_subagents(path.with_suffix("") / "subagents")
        measured[label] = session
        print(f"{label} ({path.stem[:8]}): {session['first']} to {session['last']}; {session['calls']} calls; "
              f"context at end {session['context_at_end']:,} tokens (largest {session['context_largest']:,}); "
              f"processed {session['processed_tokens']:,}; output {session['output_tokens']:,} "
              f"(thinking {session['thinking_tokens']:,}); clears {len(session['clears'])}; "
              f"subagents {session['subagents']['transcripts']} ({session['subagents']['processed_tokens']:,} processed)")
        top = ", ".join(f"{r['name']} {r['tokens']:,}" for r in session["by_category"][:4])
        print(f"   largest: {top}")
        print(f"   starter reading {session['starter_reading']['tokens']:,}; file reads {len(session['file_reads'])} files; "
              f"characters a token {session['characters_a_token_measured']}; "
              f"estimated, not measured: {session['estimated_not_measured_tokens']:,}")
        unread = session["not_read"] | {f"subagents: {k}": v for k, v in session["subagents"]["not_read"].items()}
        print("   NOT READ: " + ("; ".join(f"{k}: {v}" for k, v in sorted(unread.items())) or "nothing"))
        if session["not_attributed"]:
            print("   NOT ATTRIBUTED (tokens): " + "; ".join(f"{k}: {v:,}" for k, v in session["not_attributed"].items()))
    if args.out:
        written = results.write_new(Path(args.out), {"sessions": measured}, default=str)
        print(f"wrote {written.name}: every table, {len(measured)} sessions")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        sys.exit(main())
