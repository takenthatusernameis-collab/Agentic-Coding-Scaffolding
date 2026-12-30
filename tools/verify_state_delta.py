#!/usr/bin/env python3
"""Verify repository state, skipping redundant re-runs via a state-delta guard.

Every activation previously re-ran the full verification battery
(``refresh_scaffold --check``, ``scan_untested``, ``tests.test_public_api``,
``tests.test_scaffold_sync``, ``tests.test_doctests``)
against unchanged state and then manufactured a duplicate handover entry just to
satisfy the CI checkpoint gate. That is a repeated no-op verification cycle
(AVOIDABLE_PROCESS_DELAY).

This tool records the HEAD at which verification last passed in
``.kilo/last_verified.checkpoint``. When the working tree is clean and no
source-relevant file has changed since that checkpoint, the battery is skipped.
When ``tests/`` changed since the last recorded full-suite run, a note is emitted
so test-authoring regressions are not hidden by the clean-tree fast path.
When state has changed, the battery runs and the checkpoint is advanced.

Usage:
    python tools/verify_state_delta.py [--full] [--record-full-suite] [--diff]

With ``--full`` the battery always runs and the checkpoint ``head`` is always
advanced, but it does not run the full suite: ``full_suite_head`` is preserved
so a cheap battery run cannot manufacture full-suite provenance. With
``--record-full-suite`` the checkpoint records ``full_suite_head`` as the
current HEAD; that flag is an attestation and must be called only after a real
full suite (for example ``make test-full`` or ``python -m pytest tests/``), it
does not run the suite itself. With ``--diff`` the source-relevant files changed
since the last verified checkpoint are listed before a battery run on that
changed state.
With ``--probe`` the tool performs only the clean-tree/state-delta decision and
exits with a stable code (0 = verified at HEAD, 1 = no source-relevant change
since the verified checkpoint, 2 = verification/tests required) without running
the battery. This gives ``make test`` a single-process decision on the hot path.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = ROOT / ".kilo" / "last_verified.checkpoint"

#: Paths whose changes invalidate the verified checkpoint. ``tools/*.py`` is
#: included so an edit to the verification tooling itself forces a fresh battery
#: run instead of trusting a checkpoint produced by the old code. The documents
#: that name the project are included because ``refresh_scaffold.py`` embeds
#: them as templates and ``tests.test_scaffold_sync`` asserts they stay in sync.
SOURCE_GLOBS = (
    "*.py",
    "Makefile",
    "pyproject.toml",
    "scaffold.sh",
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    ".kilo/command/scaffold-project.md",
    "tools/*.py",
)


def run(cmd: list[str], timeout: float = 30.0) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, cwd=ROOT, text=True, capture_output=True, check=False, timeout=timeout
    )


def _ref_exists(ref: str) -> bool:
    """Return ``True`` when *ref* resolves to a commit in this repository."""
    result = run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        timeout=5.0,
    )
    return result.returncode == 0


def working_tree_clean() -> bool:
    """Return ``True`` when ``git status --porcelain`` reports no changes.

    The marker this guard writes is its own output, not a source change, so it
    is excluded: after the guard advances the checkpoint the tree is dirty only
    because of the marker, and a subsequent invocation must still skip the
    battery instead of re-verifying the same HEAD.
    """
    result = run(
        ["git", "status", "--porcelain", "--", ".", ":!.kilo/last_verified.checkpoint"],
        timeout=5.0,
    )
    assert isinstance(result.stdout, str)
    return result.stdout.strip() == ""


def head() -> str:
    result = run(["git", "rev-parse", "HEAD"], timeout=5.0)
    assert isinstance(result.stdout, str)
    return result.stdout.strip()


def read_marker() -> dict | None:
    """Return the checkpoint marker, or ``None`` when it is absent or unusable.

    A marker is usable only when it is a JSON object whose ``head`` is a
    non-empty string and whose optional ``full_suite_head`` is a string. Any
    other shape (a partially written file, a hand-edited checkpoint, an older
    schema, or a JSON list) is treated exactly like a missing marker, so the
    callers force a fresh verification instead of raising ``KeyError`` or
    ``TypeError`` from ``marker["head"]`` and ``marker["full_suite_head"]``.
    """
    if not MARKER.is_file():
        return None
    try:
        data = json.loads(MARKER.read_text())
    except (ValueError, OSError):
        return None
    if not isinstance(data, dict):
        return None
    marker_head = data.get("head")
    if not isinstance(marker_head, str) or not marker_head:
        return None
    full_suite_head = data.get("full_suite_head")
    if full_suite_head is not None and not isinstance(full_suite_head, str):
        return None
    return data


def write_marker(data: dict) -> None:
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    MARKER.write_text(json.dumps(data, indent=2) + "\n")


def _changed_and_untracked_since(ref: str) -> tuple[list[str], list[str]]:
    """Return (changed, untracked) source-relevant files since *ref*.

    ``git status`` does not accept a commit argument: a bare ``<ref>`` before
    ``--`` is interpreted as a pathspec, so the previous
    ``git status --porcelain <ref> -- <paths>`` form always matched nothing and
    reported an empty delta on a clean tree. That silently skipped the
    verification battery even after source files changed between *ref* and the
    working tree. The tracked delta is therefore taken from
    ``git diff --name-only <ref>`` and the untracked files from a plain
    ``git status --porcelain --untracked-files=all`` (untracked files are
    relative to the working tree, not to *ref*).
    """
    if not _ref_exists(ref):
        print(
            f"[verify-state-delta] Cannot resolve {ref!r}; treating state as changed.",
            file=sys.stderr,
        )
        return ["<unknown>"], []
    globs = list(SOURCE_GLOBS)
    diff_result = run(["git", "diff", "--name-only", ref, "--"] + globs, timeout=5.0)
    if diff_result.returncode != 0:
        print(
            f"[verify-state-delta] Cannot diff against {ref!r}; treating state as changed.",
            file=sys.stderr,
        )
        return ["<unknown>"], []
    changed = [line.strip() for line in diff_result.stdout.splitlines() if line.strip()]
    status_result = run(
        ["git", "status", "--porcelain", "--untracked-files=all", "--"] + globs,
        timeout=5.0,
    )
    if status_result.returncode != 0:
        print(
            "[verify-state-delta] Cannot list untracked files; treating state as changed.",
            file=sys.stderr,
        )
        return ["<unknown>"], []
    untracked = [
        line[3:].strip()
        for line in status_result.stdout.splitlines()
        if line.startswith("??")
    ]
    return changed, untracked


def diff_since(ref: str) -> list[str]:
    """Return changed source-relevant files between *ref* and the working tree."""
    changed, _ = _changed_and_untracked_since(ref)
    return changed


def untracked_source_files() -> list[str]:
    """Return untracked source-relevant files (including repository-root paths)."""
    _, untracked = _changed_and_untracked_since("HEAD")
    return untracked


def source_changed_since(ref: str) -> bool:
    """Return True when any source-relevant file changed between *ref* and now."""
    changed, untracked = _changed_and_untracked_since(ref)
    return bool(changed) or bool(untracked)


def tests_changed_since(ref: str) -> bool:
    """Return True when any file under tests/ changed since *ref*."""
    result = run(["git", "diff", "--name-only", ref, "--", "tests"], timeout=5.0)
    if result.returncode != 0:
        return True
    if [line for line in result.stdout.splitlines() if line.strip()]:
        return True
    result = run(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", "tests"],
        timeout=5.0,
    )
    if result.returncode != 0:
        return True
    return bool([line for line in result.stdout.splitlines() if line.startswith("?? ")])



def battery_ok() -> bool:
    """Run the verification battery; return True when every check passes."""
    checks = [
        (["python", "tools/refresh_scaffold.py", "--check"], "refresh_scaffold --check", 10.0),
        (["python", "tools/scan_untested.py"], "scan_untested", 10.0),
        (
            ["python", "-m", "unittest", "tests.test_public_api"],
            "tests.test_public_api",
            15.0,
        ),
        (
            ["python", "-m", "unittest", "tests.test_scaffold_sync"],
            "tests.test_scaffold_sync",
            15.0,
        ),
        (
            ["python", "-m", "unittest", "tests.test_doctests"],
            "tests.test_doctests",
            30.0,
        ),
    ]
    ok = True
    with ThreadPoolExecutor(max_workers=len(checks)) as executor:
        future_to_label = {
            executor.submit(run, cmd, timeout): label for cmd, label, timeout in checks
        }
        for future in future_to_label:
            label = future_to_label[future]
            try:
                result = future.result()
            except subprocess.TimeoutExpired:
                ok = False
                print(f"[verify-state-delta] {label} timed out", file=sys.stderr)
                continue
            if result.returncode != 0:
                ok = False
                print(f"[verify-state-delta] {label} failed:")
                print(result.stdout, end="")
                print(result.stderr, end="", file=sys.stderr)
            # Stderr on a successful run (e.g. ResourceWarnings from doctest
            # modules using tempfile) is expected and must not be reported as a
            # failure.
    return ok


def probe_decision() -> int:
    """Return a stable exit code describing the clean-tree verification state.

    0: working tree is clean and HEAD is already verified.
    1: working tree is clean and no source-relevant file changed since the last
       verified checkpoint.
    2: verification or tests are required (dirty tree, no checkpoint, or source
       changed).
    """
    if not working_tree_clean():
        return 2
    marker = read_marker()
    if marker is None:
        return 2
    current_head = head()
    if marker.get("head") == current_head:
        return 0
    changed, untracked = _changed_and_untracked_since(marker["head"])
    return 2 if changed or untracked else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the state-delta verification battery and update the checkpoint."
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help=(
            "always run the verification battery and advance the checkpoint head; "
            "preserves full_suite_head (this does not run the full suite)"
        ),
    )
    parser.add_argument(
        "--record-full-suite",
        action="store_true",
        help=(
            "record that a real full suite run accompanied verification and set "
            "full_suite_head to the current HEAD (call after make test-full or "
            "python -m pytest tests/; this flag does not run the suite)"
        ),
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="list source-relevant files changed since the last verified checkpoint",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help=(
            "exit with 0/1/2 for the clean-tree state-delta decision without "
            "running the verification battery"
        ),
    )
    ns = parser.parse_args(argv)
    force_full = ns.full
    show_diff = ns.diff
    record_full_suite = ns.record_full_suite
    if ns.probe:
        return probe_decision()
    current_head = head()

    if not force_full and working_tree_clean():
        marker = read_marker()
        if marker is not None and marker.get("head") == current_head:
            if record_full_suite:
                pass  # fall through to record marker update below
            else:
                print(
                    "[verify-state-delta] Working tree clean and HEAD matches the "
                    "last verified checkpoint; skipping redundant verification."
                )
                return 0
        if marker is not None:
            # Compute the source delta once. It feeds both the optional --diff
            # listing and the skip decision. ``untracked_source_files`` ignores
            # its ref and reads the live worktree, so one
            # ``_changed_and_untracked_since`` call returns the tracked delta
            # from the checkpoint plus the current untracked set without a
            # second diff+status subprocess pair.
            tracked, untracked = _changed_and_untracked_since(marker["head"])
            changed = tracked + untracked
            if show_diff and changed:
                for path in sorted(set(changed)):
                    print(f"[verify-state-delta] changed: {path}")
            if not changed and not record_full_suite:
                print(
                    "[verify-state-delta] Working tree clean and no source-relevant "
                    "file changed since the last verified checkpoint; skipping "
                    "redundant verification."
                )
                return 0

    print("[verify-state-delta] Running verification battery...")
    if not battery_ok():
        print(
            "[verify-state-delta] Verification battery failed; checkpoint not advanced.",
            file=sys.stderr,
        )
        return 1

    marker = read_marker() or {}
    if marker.get("head") != current_head or record_full_suite or force_full:
        new_marker = {"head": current_head}
        # --full runs only the cheap battery and must never rewrite
        # full_suite_head: that value must name a commit where a real full
        # suite ran. --record-full-suite is the explicit attestation that the
        # caller ran a full suite at this commit.
        if record_full_suite:
            new_marker["full_suite_head"] = current_head
        elif "full_suite_head" in marker:
            new_marker["full_suite_head"] = marker["full_suite_head"]
        write_marker(new_marker)
        # The trailing "tests changed" note must compare against the
        # full-suite provenance that is now in effect, not the pre-update
        # ``marker``. Reading the stale ``marker`` warned that tests changed
        # since ``full_suite_head`` even when ``--record-full-suite`` had just
        # recorded a full run at the current HEAD, which could prompt a
        # redundant full-suite re-run (an avoidable delay).
        marker = new_marker
        print(f"[verify-state-delta] Verification passed; checkpoint advanced to {current_head}.")
    else:
        print(f"[verify-state-delta] Verification passed; checkpoint already at {current_head}.")
    # ``--record-full-suite`` asserts that a full ``unittest discover`` run
    # accompanied this verification, so the provenance recorded above already
    # covers the tests of the current working tree. Warning in the same run
    # would report the run the caller just made as missing, which only prompts
    # a redundant second full-suite run (an avoidable delay). A plain or
    # ``--full`` run still warns, because its battery does not run the suite.
    if (
        marker.get("full_suite_head")
        and not record_full_suite
        and tests_changed_since(marker["full_suite_head"])
    ):
        print(
            "[verify-state-delta] Note: tests/ changed since last recorded full-suite run "
            f"({marker['full_suite_head'][:12]}). Run `make test-full` or `python -m pytest "
            "tests/` to exercise test-only changes."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
