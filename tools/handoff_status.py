#!/usr/bin/env python3
"""Check the durable handoff's structure and the verification checkpoint.

The handoff files are append-only logs, and repeated handoffs have historically
left duplicate ``## Next task`` sections and duplicate session headers behind.
A reader who greps for the next task can then hit a stale block from an older
HEAD. This guard makes that regression detectable in one command.

Checks performed on ``.kilo/next_task.md``:

* a ``## Current-state quick card`` section exists;
* there is exactly one ``## Next task`` section and it is the last section in
  the file (nothing but blank lines may follow it);
* no two session sections share a header or a verified HEAD;
* the quick card's `git diff --stat` range ends at the quick-card HEAD or
  the current HEAD, catching a refresh that swaps only the HEAD hash and
  leaves the diff range from an older commit;
* every ``Current state: HEAD is ...`` in the ``## Next task`` body names the
  current HEAD or its first parent, catching a stale prose value that the
  quick-card check would miss.

When ``status`` is supplied (the CLI defaults to ``PROJECT_STATUS.md``), the
same quick-card/next-task shape is checked there too and its quick-card HEAD
must match the handoff's, because the status file is a second durable copy
and has historically drifted behind the handoff.

It also validates the JSON checkpoint written by
``tools/verify_state_delta.py``: ``head`` must be a non-empty string and the
optional ``full_suite_head``, when present, must be a string.

The quick card records the session-start HEAD, so it normally equals the
current HEAD or its first parent (the handoff commit that carries the refresh).
A quick card older than the first parent is reported as a stale refresh, since
it can send the next agent to a task from an older HEAD.

Usage:
    python tools/handoff_status.py [--file PATH] [--marker PATH] [--status PATH]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HANDOFF = ROOT / ".kilo" / "next_task.md"
DEFAULT_MARKER = ROOT / ".kilo" / "last_verified.checkpoint"
DEFAULT_STATUS = ROOT / "PROJECT_STATUS.md"

QUICK_CARD = re.compile(r"^## Current-state quick card\b", re.M)
NEXT_TASK = re.compile(r"^## Next task\b", re.M)
SESSION = re.compile(r"^## This session\b", re.M)
HEAD = re.compile(r"HEAD\s+`?([0-9a-f]{7,40})`?")
QUICK_CARD_HEAD = re.compile(r"HEAD at session start\s+`?([0-9a-f]{7,40})`?")
DIFF_RANGE = re.compile(
    r"git diff --stat\s+`?([0-9a-f]{7,40})`?\s+`?([0-9a-f]{7,40})`?"
)
CURRENT_STATE_HEAD = re.compile(
    r"Current state:\s*HEAD is\s+`?([0-9a-f]{7,40})`?"
)


def _blocks(text: str) -> list[tuple[str, str]]:
    """Split Markdown into ``(heading, body)`` pairs at level-2 headings."""
    matches = list(re.finditer(r"^## .*$", text, re.MULTILINE))
    if not matches:
        return []
    blocks: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        blocks.append((match.group(0), text[match.end() : end].rstrip("\n")))
    return blocks


def _marker_problems(
    marker: Path,
    current_head: str | None = None,
    parent_head: str | None = None,
    quick_head: str | None = None,
) -> list[str]:
    if not marker.is_file():
        return [f"checkpoint missing: {marker}"]
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"checkpoint unreadable: {exc}"]
    if not isinstance(data, dict):
        return ["checkpoint must be a JSON object"]
    head = data.get("head")
    if not isinstance(head, str) or not head:
        return ["checkpoint 'head' must be a non-empty string"]
    allowed = [h for h in (current_head, parent_head) if h]
    if allowed and not any(_same_commit(head, h) for h in allowed):
        return [
            f"checkpoint 'head' `{head}` is stale "
            f"(current HEAD `{current_head or 'none'}`, parent "
            f"`{parent_head or 'none'}`)"
        ]
    if quick_head and not _same_commit(head, quick_head):
        quick_allowed = [h for h in (current_head, parent_head) if h]
        if quick_head and current_head and _same_commit(quick_head, current_head):
            return [
                f"checkpoint 'head' `{head}` is stale "
                f"(quick card HEAD `{quick_head}`)"
            ]
    full_suite_head = data.get("full_suite_head")
    if full_suite_head is not None and not isinstance(full_suite_head, str):
        return ["checkpoint 'full_suite_head' must be a string when present"]
    return []


def _git_rev(*args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return value or None


def _same_commit(left: str, right: str) -> bool:
    return left.startswith(right) or right.startswith(left)


def _quick_card_head(text: str) -> str | None:
    """Return the quick card's session-start HEAD, or ``None`` when absent."""
    for heading, body in _blocks(text):
        if QUICK_CARD.match(heading):
            match = QUICK_CARD_HEAD.search(body)
            return match.group(1) if match else None
    return None


def _structural_problems(text: str, label: str = "handoff") -> list[str]:
    """Return shape problems for a durable handoff/status document."""
    problems: list[str] = []
    blocks = _blocks(text)
    headings = [heading for heading, _ in blocks]

    if sum(1 for heading in headings if QUICK_CARD.match(heading)) != 1:
        problems.append("expected exactly one '## Current-state quick card' section")

    next_indices = [i for i, heading in enumerate(headings) if NEXT_TASK.match(heading)]
    if len(next_indices) != 1:
        problems.append(
            f"expected exactly one '## Next task' section, found {len(next_indices)}"
        )
    elif next_indices[0] != len(headings) - 1:
        problems.append(
            "'## Next task' is not the last section; stale next-task blocks remain"
        )

    session_heads = [heading for heading in headings if SESSION.match(heading)]
    if len(session_heads) != len(set(session_heads)):
        duplicates = sorted({h for h in session_heads if session_heads.count(h) > 1})
        problems.append(f"duplicate session headers in {label}: {duplicates}")

    session_heads_with_sha = [
        match.group(1)
        for heading in session_heads
        if (match := HEAD.search(heading)) is not None
    ]
    duplicated_heads = sorted(
        {head for head in session_heads_with_sha if session_heads_with_sha.count(head) > 1}
    )
    if duplicated_heads:
        problems.append(f"duplicate verified HEADs in {label}: {duplicated_heads}")

    return problems


def _quick_card_problems(
    text: str,
    current_head: str | None,
    parent_head: str | None,
    expected_quick_head: str | None = None,
) -> list[str]:
    """Return quick-card staleness problems for one durable document.

    When ``expected_quick_head`` is supplied (the secondary status copy), its
    quick card must also name the same HEAD as the primary handoff.
    """
    problems: list[str] = []
    if not re.search(r"HEAD at session start", text):
        problems.append("quick card does not record 'HEAD at session start'")
        return problems

    quick_head = None
    quick_body = ""
    for heading, body in _blocks(text):
        if QUICK_CARD.match(heading):
            match = QUICK_CARD_HEAD.search(body)
            quick_head = match.group(1) if match else None
            quick_body = body
            break

    if quick_head and current_head:
        allowed = [current_head]
        if parent_head:
            allowed.append(parent_head)
        if not any(_same_commit(quick_head, head) for head in allowed):
            problems.append(
                f"quick card HEAD `{quick_head}` is stale "
                f"(current HEAD `{current_head}`, parent "
                f"`{parent_head or 'none'}`; expected the current HEAD "
                "or its first parent)"
            )
        if expected_quick_head and not _same_commit(quick_head, expected_quick_head):
            problems.append(
                f"quick card HEAD `{quick_head}` does not match the handoff "
                f"quick card HEAD `{expected_quick_head}`"
            )
        range_match = DIFF_RANGE.search(quick_body)
        if range_match:
            range_end = range_match.group(2)
            range_allowed = [quick_head, current_head]
            if not any(_same_commit(range_end, head) for head in range_allowed):
                problems.append(
                    f"quick card diff range ends at `{range_end}` but the "
                    f"quick card HEAD is `{quick_head}` (current HEAD "
                    f"`{current_head}`); stale refresh"
                )
    return problems


def _next_task_body(text: str) -> str | None:
    """Return the body of the single ``## Next task`` section, if any."""
    for heading, body in _blocks(text):
        if NEXT_TASK.match(heading):
            return body
    return None


def _current_state_problems(
    text: str,
    current_head: str | None,
    parent_head: str | None,
    label: str,
) -> list[str]:
    """Reject stale ``Current state: HEAD is ...`` values in the next task.

    The quick card and checkpoint are only part of the handoff: the durable
    next task also restates the current HEAD in its prose. A value that is
    neither the current HEAD nor its first parent is stale and would send the
    next agent to an old task, so every occurrence in the next-task body is
    checked. Historical session entries are deliberately not inspected; only
    the authoritative next task is.
    """
    body = _next_task_body(text)
    if body is None or current_head is None:
        return []
    allowed = [current_head]
    if parent_head:
        allowed.append(parent_head)
    problems: list[str] = []
    for match in CURRENT_STATE_HEAD.finditer(body):
        value = match.group(1)
        if not any(_same_commit(value, head) for head in allowed):
            problems.append(
                f"{label} next-task 'Current state: HEAD is {value}' is stale "
                f"(current HEAD `{current_head}`, parent `{parent_head or 'none'}`; "
                "expected the current HEAD or its first parent)"
            )
    return problems


def check(
    handoff: Path = DEFAULT_HANDOFF,
    marker: Path = DEFAULT_MARKER,
    current_head: str | None = None,
    parent_head: str | None = None,
) -> list[str]:
    """Return a list of human-readable problems; empty means the handoff is current.

    When ``current_head`` is supplied, the quick card's session-start HEAD must
    be that commit or its first parent; anything older is a stale refresh. The
    next task's prose must likewise name the current HEAD or its first parent.
    """
    problems: list[str] = []
    if not handoff.is_file():
        return [f"handoff missing: {handoff}", *_marker_problems(marker)]

    text = handoff.read_text(encoding="utf-8")
    problems.extend(_structural_problems(text))
    problems.extend(_quick_card_problems(text, current_head, parent_head))
    problems.extend(_current_state_problems(text, current_head, parent_head, "handoff"))
    quick_head = _quick_card_head(text)
    problems.extend(_marker_problems(marker, current_head, parent_head, quick_head))
    return problems


def check_status(
    status: Path = DEFAULT_STATUS,
    handoff: Path = DEFAULT_HANDOFF,
    current_head: str | None = None,
    parent_head: str | None = None,
) -> list[str]:
    """Check the secondary durable copy against the primary handoff.

    ``PROJECT_STATUS.md`` is a second durable copy and has historically drifted
    behind the handoff. Its quick card must name the same HEAD as the handoff
    (or, when the handoff quick card is unavailable, the current HEAD or its
    first parent), and its document must have the same single-next-task shape.
    """
    if not status.is_file():
        return [f"status file missing: {status}"]
    text = status.read_text(encoding="utf-8")
    problems = _structural_problems(text, label="status file")
    expected = _quick_card_head(handoff.read_text(encoding="utf-8")) if handoff.is_file() else None
    problems.extend(_quick_card_problems(text, current_head, parent_head, expected))
    problems.extend(_current_state_problems(text, current_head, parent_head, "status file"))
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=Path, default=DEFAULT_HANDOFF)
    parser.add_argument("--marker", type=Path, default=DEFAULT_MARKER)
    parser.add_argument(
        "--status",
        type=Path,
        default=DEFAULT_STATUS,
        help=(
            "second durable copy to check against the handoff "
            "(default: PROJECT_STATUS.md)"
        ),
    )
    ns = parser.parse_args(argv)

    git_head = _git_rev("rev-parse", "HEAD")
    git_parent = _git_rev("rev-parse", "HEAD~1") if git_head else None
    problems = check(ns.file, ns.marker, git_head, git_parent)
    problems.extend(check_status(ns.status, ns.file, git_head, git_parent))
    handoff_head = ""
    if ns.file.is_file():
        headings = [heading for heading, _ in _blocks(ns.file.read_text(encoding="utf-8"))]
        for heading in headings:
            if SESSION.match(heading) and (match := HEAD.search(heading)):
                handoff_head = match.group(1)
                break
    if problems:
        for problem in problems:
            print(f"handoff_status: {problem}", file=sys.stderr)
        return 1

    print(f"handoff_status: OK ({ns.file})")
    if git_head:
        print(f"handoff_status: git HEAD: {git_head}")
    if handoff_head:
        print(f"handoff_status: first HEAD in handoff: {handoff_head}")
    if ns.marker.is_file():
        try:
            marker_head = json.loads(ns.marker.read_text(encoding="utf-8")).get("head")
        except (OSError, ValueError):
            marker_head = None
        if marker_head:
            print(f"handoff_status: verified checkpoint: {marker_head}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
