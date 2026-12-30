"""Tests for the durable-handoff structural guard.

The guard catches the regression that repeated handoffs left multiple
``## Next task`` sections and duplicate session headers behind, which can send
the next agent to a stale task from an older HEAD.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "handoff_status.py"


def load_tool_module():
    spec = importlib.util.spec_from_file_location("handoff_status_cli", TOOL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_check():
    return load_tool_module().check


def load_tool():
    return load_tool_module()


check = load_check()
check_status = load_tool_module().check_status


def fake_git(*args: str) -> str | None:
    if args[:2] == ("rev-parse", "HEAD"):
        return "def5678"
    if args[:2] == ("rev-parse", "HEAD~1"):
        return "abc1234"
    return None


check = load_check()


def write_document(
    path: Path,
    *,
    sessions: int = 1,
    next_tasks: int = 1,
    trailing_session: bool = False,
    heads: list[str] | None = None,
    descriptors: list[str] | None = None,
    quick_head: str = "abc1234",
    quick_note: str = "",
) -> None:
    parts = [
        "## Current-state quick card (read first)\n",
        f"- HEAD at session start `{quick_head}`.{quick_note}\n",
    ]
    for index in range(sessions):
        head = heads[index] if heads else f"abc123{index}"
        descriptor = (
            descriptors[index] if descriptors else "bootstrap/verification"
        )
        parts.append(
            f"## This session (2026-12-20, HEAD {head} — {descriptor})\n\n"
            f"Body {index}.\n"
        )
    for _ in range(next_tasks):
        parts.append("## Next task\n\nAct on a genuine state delta.\n")
    if trailing_session:
        parts.append(
            "## This session (2026-12-20, HEAD def5678 — bootstrap/verification)\n\n"
            "After the next task.\n"
        )
    path.write_text("\n".join(parts), encoding="utf-8")


class HandoffStatusTests(unittest.TestCase):
    def test_valid_handoff_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff)
            marker.write_text(json.dumps({"head": "abc1234", "full_suite_head": "abc1234"}))
            self.assertEqual(check(handoff, marker), [])

    def test_duplicate_next_task_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, next_tasks=2)
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(
                any("exactly one '## Next task'" in problem for problem in problems),
                problems,
            )

    def test_next_task_must_be_last(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, trailing_session=True)
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(
                any("not the last section" in problem for problem in problems),
                problems,
            )

    def test_duplicate_session_headers_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, sessions=2, heads=["abc1234", "abc1234"])
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(
                any("duplicate session headers" in problem for problem in problems),
                problems,
            )

    def test_duplicate_head_in_sessions_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(
                handoff,
                sessions=2,
                heads=["abc1234", "abc1234"],
                descriptors=["bootstrap/verification", "correction"],
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(
                any("duplicate verified HEADs" in problem for problem in problems),
                problems,
            )

    def test_current_quick_card_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff)
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(handoff, marker, current_head="abc1234"),
                [],
            )

    def test_one_commit_behind_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff)
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(
                    handoff,
                    marker,
                    current_head="def5678",
                    parent_head="abc1234",
                ),
                [],
            )

    def test_stale_quick_card_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(
                handoff,
                marker,
                current_head="def5678",
                parent_head="9999999",
            )
            self.assertTrue(
                any("quick card HEAD" in problem and "stale" in problem for problem in problems),
                problems,
            )

    def test_quick_card_diff_range_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(
                handoff,
                quick_head="abc1234",
                quick_note=" `git diff --stat 1111111 2222222` touches files.",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(
                handoff,
                marker,
                current_head="def5678",
                parent_head="9999999",
            )
            self.assertTrue(
                any(
                    "diff range ends at" in problem and "stale refresh" in problem
                    for problem in problems
                ),
                problems,
            )

    def test_quick_card_diff_range_matching_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(
                handoff,
                quick_head="abc1234",
                quick_note=" `git diff --stat 1111111 abc1234` touches files.",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(
                    handoff,
                    marker,
                    current_head="def5678",
                    parent_head="abc1234",
                ),
                [],
            )

    def test_stale_current_state_head_in_next_task_is_rejected(self) -> None:
        # The quick card can be current while the next-task prose restates an
        # older HEAD; that is exactly the stale paragraph the quick-card check
        # misses, so every Current state value in the next-task body is checked.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            handoff.write_text(
                "## Current-state quick card (read first)\n"
                "- HEAD at session start `abc1234`.\n\n"
                "## Next task\n\n"
                "Current state: HEAD is `9999999`.\n",
                encoding="utf-8",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(
                handoff,
                marker,
                current_head="def5678",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("Current state" in p and "stale" in p for p in problems),
                problems,
            )

    def test_current_state_head_equal_to_parent_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            handoff.write_text(
                "## Current-state quick card (read first)\n"
                "- HEAD at session start `abc1234`.\n\n"
                "## Next task\n\n"
                "Current state: HEAD is `abc1234`.\n",
                encoding="utf-8",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(
                    handoff,
                    marker,
                    current_head="def5678",
                    parent_head="abc1234",
                ),
                [],
            )

    def test_current_state_in_historical_session_is_not_checked(self) -> None:
        # Only the authoritative next task is inspected; an old session entry
        # describing a past HEAD must not fail the guard.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            handoff.write_text(
                "## Current-state quick card (read first)\n"
                "- HEAD at session start `abc1234`.\n\n"
                "## This session (2026-12-30, HEAD 9999999 — old)\n\n"
                "Current state: HEAD is `9999999`.\n\n"
                "## Next task\n\n"
                "Current state: HEAD is `abc1234`.\n",
                encoding="utf-8",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(
                    handoff,
                    marker,
                    current_head="def5678",
                    parent_head="abc1234",
                ),
                [],
            )

    def test_status_stale_current_state_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            status.write_text(
                "## Current-state quick card (read first)\n"
                "- HEAD at session start `abc1234`.\n\n"
                "## Next task\n\n"
                "Current state: HEAD is `9999999`.\n",
                encoding="utf-8",
            )
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check_status(
                status,
                handoff,
                current_head="def5678",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("status file" in p and "Current state" in p and "stale" in p for p in problems),
                problems,
            )

    def test_invalid_marker_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff)
            marker.write_text(json.dumps({"full_suite_head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(any("'head'" in problem for problem in problems), problems)

    def test_stale_marker_head_is_rejected(self) -> None:
        # Marker head older than quick card/current/parent HEAD must be rejected.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "9999999"}))
            problems = check(
                handoff,
                marker,
                current_head="def5678",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("checkpoint 'head'" in problem and "stale" in problem for problem in problems),
                problems,
            )

    def test_marker_head_matching_quick_card_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(handoff, marker, current_head="abc1234", parent_head="9999999"),
                [],
            )

    def test_marker_head_matching_current_head_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "def5678"}))
            self.assertEqual(
                check(handoff, marker, current_head="def5678", parent_head="abc1234"),
                [],
            )

    def test_marker_head_matching_parent_head_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check(handoff, marker, current_head="def5678", parent_head="abc1234"),
                [],
            )

    def test_empty_marker_head_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            marker.write_text(json.dumps({"head": ""}))
            problems = check(handoff, marker)
            self.assertTrue(any("non-empty string" in problem for problem in problems), problems)

    def test_missing_quick_card_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            handoff.write_text("## Next task\n\nAct.\n", encoding="utf-8")
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check(handoff, marker)
            self.assertTrue(any("quick card" in problem for problem in problems), problems)

    def test_status_quick_card_must_match_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            write_document(status, quick_head="def5678")
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check_status(
                status,
                handoff,
                current_head="def5678",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("does not match the handoff" in problem for problem in problems),
                problems,
            )

    def test_status_matching_handoff_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            write_document(status, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "abc1234"}))
            self.assertEqual(
                check_status(
                    status,
                    handoff,
                    current_head="def5678",
                    parent_head="abc1234",
                ),
                [],
            )

    def test_missing_status_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff)
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check_status(
                root / "missing.md",
                handoff,
                current_head="abc1234",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("status file missing" in problem for problem in problems),
                problems,
            )

    def test_status_duplicate_next_task_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            write_document(status, quick_head="abc1234", next_tasks=2)
            marker.write_text(json.dumps({"head": "abc1234"}))
            problems = check_status(
                status,
                handoff,
                current_head="def5678",
                parent_head="abc1234",
            )
            self.assertTrue(
                any("exactly one '## Next task'" in problem for problem in problems),
                problems,
            )

    def test_cli_checks_status_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(handoff, quick_head="abc1234")
            write_document(status, quick_head="def5678")
            marker.write_text(json.dumps({"head": "abc1234"}))

            module = load_tool()
            original = module._git_rev

            module._git_rev = fake_git
            stderr = io.StringIO()
            try:
                with contextlib.redirect_stderr(stderr):
                    rc = module.main(
                        [
                            "--file",
                            str(handoff),
                            "--marker",
                            str(marker),
                            "--status",
                            str(status),
                        ]
                    )
            finally:
                module._git_rev = original
            self.assertEqual(rc, 1)
            self.assertIn("does not match the handoff", stderr.getvalue())


    def test_cli_reports_latest_session_head_not_oldest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / "next_task.md"
            status = root / "PROJECT_STATUS.md"
            marker = root / "last_verified.checkpoint"
            write_document(
                handoff,
                sessions=3,
                heads=["1111111", "2222222", "abc1234"],
                quick_head="abc1234",
            )
            write_document(status, quick_head="abc1234")
            marker.write_text(json.dumps({"head": "abc1234"}))

            module = load_tool()
            original = module._git_rev
            module._git_rev = fake_git
            stdout = io.StringIO()
            try:
                with contextlib.redirect_stdout(stdout):
                    rc = module.main(
                        [
                            "--file",
                            str(handoff),
                            "--marker",
                            str(marker),
                            "--status",
                            str(status),
                        ]
                    )
            finally:
                module._git_rev = original
            output = stdout.getvalue()
            self.assertEqual(rc, 0, output)
            self.assertIn("quick card HEAD: abc1234", output)
            self.assertIn("latest session HEAD in handoff: abc1234", output)
            self.assertNotIn("first HEAD in handoff", output)
            self.assertNotIn("1111111", output)
            self.assertNotIn("2222222", output)


if __name__ == "__main__":
    unittest.main()
