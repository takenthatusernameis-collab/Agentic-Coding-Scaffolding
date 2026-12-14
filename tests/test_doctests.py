"""Repo-wide enforcement of the doctest examples.

Every top-level module documents its helpers with doctest examples. Those
examples are the executable specification of the public API, but nothing ran
them, so a wrong expected value or an example that no longer parses could rot
silently. This suite runs the examples of every top-level module so such a
regression fails the build.

The examples are run with no option flags, so an expected value has to match
the real output exactly. A module that genuinely needs a wildcard opts in per
example with ``# doctest: +ELLIPSIS``. The environment is snapshotted and
restored around the run because a doctest may set an environment variable (for
example :func:`env_utils.ensure_env`) and the suite must not leak that state
into the tests that run after it.

Examples must also be hermetic with respect to the filesystem: they use a
fresh :class:`tempfile.TemporaryDirectory` per example rather than a fixed
shared path such as ``tempfile.gettempdir()`` joined with a literal filename
or a literal ``"/tmp/..."`` path. Fixed names collide when examples run in
parallel and leak stale state between runs (a leftover file makes an example
that expects absence fail, and append/read examples observe prior contents).
A bare ``tempfile.mkdtemp()`` leaks its directory unless the same example
removes it (for example with :func:`shutil.rmtree`). The
``TestDoctestHermeticity`` suite below enforces those rules.
"""

import ast
import doctest
import importlib
import io
import os
import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _iter_module_names():
    """Return the importable name of every top-level module in the repository.

    Modules whose names start with an underscore are private by convention and
    are excluded, matching the discovery of ``tests.test_public_api``.
    """
    return [
        path.stem
        for path in sorted(REPOSITORY_ROOT.glob("*.py"))
        if not path.name.startswith("_")
    ]


def hermeticity_violations(docstring: str) -> list[str]:
    """Return doctest example lines that use a shared or leaking temp path.

    Only lines that are part of a doctest example (``>>>``/``...`` prompts)
    are inspected; prose mentioning a temp helper is not a violation. A line
    is a violation when it builds a path from ``tempfile.gettempdir()``,
    assigns a literal ``"/tmp/..."`` path, or calls ``tempfile.mkdtemp()``
    when no example line in the same docstring removes the directory tree
    (``shutil.rmtree``).
    """
    lines = [
        line.strip()
        for line in docstring.splitlines()
        if line.strip().startswith((">>>", "..."))
    ]
    cleaned = any("rmtree" in line for line in lines)
    violations: list[str] = []
    for line in lines:
        if "gettempdir()" in line or re.search(r'["\']/tmp/', line):
            violations.append(line)
        elif "mkdtemp()" in line and not cleaned:
            violations.append(line)
    return violations


def _docstring_violations(path: Path) -> list[str]:
    """Return ``path:name: line`` entries for every non-hermetic doctest."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    findings: list[str] = []
    nodes: list[ast.AST] = [tree]
    nodes.extend(ast.walk(tree))
    for node in nodes:
        if not isinstance(
            node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            continue
        docstring = ast.get_docstring(node)
        if not docstring or ">>>" not in docstring:
            continue
        name = getattr(node, "name", "<module>")
        for line in hermeticity_violations(docstring):
            findings.append(f"{path.name}:{name}: {line}")
    return findings


class TestDoctests(unittest.TestCase):
    """Every doctest example in every top-level module must pass."""

    modules: list[str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.modules = _iter_module_names()

    def test_modules_are_discovered(self) -> None:
        self.assertGreater(len(self.modules), 0, "no top-level modules discovered")

    def test_every_doctest_example_passes(self) -> None:
        saved_env = os.environ.copy()
        failures: list[str] = []
        attempted = 0
        try:
            import warnings

            finder = doctest.DocTestFinder(recurse=True)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", ResourceWarning)
                for name in self.modules:
                    try:
                        module = importlib.import_module(name)
                        tests = finder.find(module, name, globs=vars(module))
                    except Exception as exc:  # pragma: no cover - defensive guard
                        failures.append(f"{name}: could not load doctests: {exc!r}")
                        continue
                    for test in tests:
                        if not test.examples:
                            continue
                        attempted += 1
                        out = io.StringIO()
                        runner = doctest.DocTestRunner(optionflags=0, verbose=False)
                        runner.run(test, out=out.write)
                        if runner.failures:
                            failures.append(f"{test.name}:\n{out.getvalue().rstrip()}")
        finally:
            os.environ.clear()
            os.environ.update(saved_env)

        self.assertGreater(attempted, 0, "no doctest examples were executed")
        self.assertEqual(failures, [], "\n\n".join(failures))


class TestDoctestHermeticity(unittest.TestCase):
    """Doctest examples must not use shared or leaking temp locations."""

    def test_flags_gettempdir_fixed_path(self) -> None:
        docstring = '>>> path = os.path.join(tempfile.gettempdir(), "x.txt")\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_literal_tmp_path(self) -> None:
        docstring = '>>> path = "/tmp/example_doctest.txt"\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_without_cleanup(self) -> None:
        docstring = ">>> tmpdir = tempfile.mkdtemp()\n"
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_rmtree_cleanup(self) -> None:
        docstring = (
            ">>> tmpdir = tempfile.mkdtemp()\n"
            ">>> shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_temporary_directory(self) -> None:
        docstring = (
            ">>> with tempfile.TemporaryDirectory() as tmp:\n"
            '...     path = os.path.join(tmp, "x.txt")\n'
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_ignores_prose_mentions(self) -> None:
        docstring = "This example uses tempfile.gettempdir() internally.\n"
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_no_repository_doctest_uses_shared_temp_locations(self) -> None:
        findings: list[str] = []
        for path in sorted(REPOSITORY_ROOT.glob("*.py")):
            if path.name.startswith("_"):
                continue
            findings.extend(_docstring_violations(path))
        self.assertEqual(findings, [], "\n".join(findings))


if __name__ == "__main__":
    unittest.main()
