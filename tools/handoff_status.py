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
* no two session sections share a header or a verified HEAD.

It also validates the JSON checkpoint written by
``tools/verify_state_delta.py``: ``head`` must be a non-empty string and the
optional ``full_suite_head``, when present, must be a string.

The quick card legitimately records the session-start HEAD, so it normally sits
one commit behind the commit that carries the refreshed card. That difference
is reported as information, not as a failure.

Usage:
    python tools/handoff_status.py [--file PATH] [--marker PATH]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HANDOFF = ROOT / ".kilo" / "next_task.md"
DEFAULT_MARKER = ROOT / ".kilo" / "last_verified.checkpoint"

QUICK_CARD = re.compile(r"^## Current-state quick card\b", re.M)
NEXT_TASK = re.compile(r"^## Next task\b", re.M)
SESSION = re.compile(r"^## This session\b", re.M)
HEAD = re.compile(r"HEAD\s+`?([0-9a-f]{7,40})`?")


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


def _marker_problems(marker: Path) -> list[str]:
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
    full_suite_head = data.get("full_suite_head")
    if full_suite_head is not None and not isinstance(full_suite_head, str):
        return ["checkpoint 'full_suite_head' must be a string when present"]
    return []


def check(handoff: Path = DEFAULT_HANDOFF, marker: Path = DEFAULT_MARKER) -> list[str]:
    """Return a list of human-readable problems; empty means the handoff is current."""
    problems: list[str] = []
    if not handoff.is_file():
        return [f"handoff missing: {handoff}", *_marker_problems(marker)]

    text = handoff.read_text(encoding="utf-8")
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
        problems.append(f"duplicate session headers: {duplicates}")

    session_heads_with_sha = [
        match.group(1)
        for heading in session_heads
        if (match := HEAD.search(heading)) is not None
    ]
    duplicated_heads = sorted(
        {head for head in session_heads_with_sha if session_heads_with_sha.count(head) > 1}
    )
    if duplicated_heads:
        problems.append(f"duplicate verified HEADs in handoff: {duplicated_heads}")

    if not re.search(r"HEAD at session start", text):
        problems.append("quick card does not record 'HEAD at session start'")

    problems.extend(_marker_problems(marker))
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=Path, default=DEFAULT_HANDOFF)
    parser.add_argument("--marker", type=Path, default=DEFAULT_MARKER)
    ns = parser.parse_args(argv)

    problems = check(ns.file, ns.marker)
    current_head = ""
    if ns.file.is_file():
        headings = [heading for heading, _ in _blocks(ns.file.read_text(encoding="utf-8"))]
        for heading in headings:
            if SESSION.match(heading) and (match := HEAD.search(heading)):
                current_head = match.group(1)
                break
    if problems:
        for problem in problems:
            print(f"handoff_status: {problem}", file=sys.stderr)
        return 1

    print(f"handoff_status: OK ({ns.file})")
    if current_head:
        print(f"handoff_status: first HEAD in handoff: {current_head}")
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
