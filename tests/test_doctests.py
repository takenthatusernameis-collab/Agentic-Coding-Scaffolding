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
A bare ``tempfile.mkdtemp()`` leaks its directory unless the creation sits
inside the ``try`` whose ``finally`` body removes the directory tree (for
example with :func:`shutil.rmtree`). Creating a tempfile with
``delete=False``, or a file with ``tempfile.mkstemp()``, likewise leaks
unless the creation sits inside the ``try`` whose ``finally`` body actually
removes the created file or closes its descriptor -- matched by the created
resource's own variable (its assignment target -- plain, attribute such as
``self.tmpdir``, walrus-bound, or bound by a ``for`` target such as
``for fd, path in [tempfile.mkstemp()]:`` -- its ``.name`` form, or name
assigned from either; for ``mkstemp()`` the fd and path targets are distinct, including
``pair[0]``/``pair[1]`` for a single variable holding the ``(fd, path)`` pair
(with the equivalent negative literals ``pair[-2]``/``pair[-1]`` and
integer-value spellings such as ``pair[+0]``/``pair[00]``/``pair[01]`` and
underscore-separated ``pair[0_0]``/``pair[0_1]``),
every level of a chained later assignment (``fd, path = alias = pair``
seeds ``alias[0]``/``alias[1]`` alongside ``fd``/``path``), and
``rest[0]``/``rest[-1]`` for a starred unpacking target (``fd, *rest =
tempfile.mkstemp()`` binds ``path`` as ``rest[0]``; note ``rest[0]`` here is
the path, not the fd -- the subscript semantics follow the starred list's
own length))
-- a creation on a ``for`` line itself is likewise exempt when the ``try`` is
the first statement of the loop body, so the ``finally`` cleans each
iteration's just-bound target (a statement before that ``try`` leaves the
resource unprotected and still flags); the restoration must enclose the
creation, not merely exist somewhere in
the docstring, and a ``finally`` cleaning up some other variable does not
count. An anonymous creation (no assignment, walrus, ``for``-target, or
``as`` binding, so the created path/fd was discarded) can never be named by a ``finally`` and is
always flagged. Manual
removal on the success path alone is not enough, because a failed example
never reaches it. The preferred pattern is a per-example
:class:`tempfile.TemporaryDirectory`, or a ``NamedTemporaryFile`` left at its
default ``delete=True`` so the context manager removes it on close; an
example that truly needs a raw descriptor opens one explicitly inside a
``TemporaryDirectory`` (``os.open``) and closes it in a ``finally`` clause.
The ``TestDoctestHermeticity`` suite below enforces those rules.

Examples must likewise be hermetic with respect to ``os.environ``: setting,
deleting, or mutating a variable through a helper (``set_env``,
``ensure_env``, ``set_env_var``, ``unset_env_var``, ``os.putenv``, ...) leaks
into standalone ``python -m doctest`` runs even though the runner above
snapshots and restores the environment. Such an example must either place
its mutations lexically inside a ``unittest.mock.patch.dict(os.environ,
...)`` ``with`` block (which restores the previous environment on exit, even
when the example fails; ``clear=True`` also makes exact-match examples such
as ``prefix_env`` independent of the variables the host already defines) or
place each mutation inside the ``try`` whose ``finally`` body removes or
restores that same variable -- a ``patch.dict`` block or a success-path
``del``/``pop``/``unset_env*`` elsewhere in the docstring does not count,
because a failed example never reaches it. The same suite enforces this
rule.

Examples must likewise be hermetic with respect to process-global state:
the working directory (``chdir``/``fchdir``), ``sys.path``, the trace
function (``settrace``), the profile function (``setprofile``), the
recursion limit (``setrecursionlimit``), the int-to-string digit limit
(``set_int_max_str_digits``), and the thread switch interval
(``setswitchinterval``). Restoring such state on the success path alone
leaks it into every later example when the example fails (a changed
working directory also strands the process inside a directory the
``TemporaryDirectory`` exit then deletes); the restoration must sit in a
``finally`` clause. The runner additionally snapshots and restores this
state around the whole run, as it already does for ``os.environ``, as
containment for any example that still leaks. The same suite enforces
the ``finally`` rule.
"""

import ast
import doctest
import importlib
import io
import os
import re
import sys
import unittest
from collections.abc import Callable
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


_DELETE_FALSE_RE = re.compile(r"\bdelete\s*=\s*False\b")
_MKDTEMP_RE = re.compile(r"\bmkdtemp\s*\(")
_MKSTEMP_RE = re.compile(r"\bmkstemp\s*\(")
_FINALLY_RE = re.compile(r"\bfinally\s*:")
_TRY_RE = re.compile(r"\btry\s*:")
_IDENTIFIER_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_DOTTED_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+")
_SUBSCRIPTED_NAME_RE = re.compile(
    r"^([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\s*\[\s*([+-]?\s*\d(?:_?\d)*)\s*\]$"
)
_SUBSCRIPTED_NAME_SEARCH_RE = re.compile(
    r"([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\s*\[\s*([+-]?\s*\d(?:_?\d)*)\s*\]"
)
# Subscript indices are canonicalised by integer value -- ``+0``/``00``/``-0``
# -> ``0``, ``+1``/``01`` -> ``1``, ``-01`` -> ``-1``, ``0_0`` -> ``0``,
# ``0_1`` -> ``1``, ``-0_1`` -> ``-1``, ``1_0`` -> ``10`` -- but not by
# equivalence:
# ``pair[-1]`` stays ``pair[-1]`` because the equivalent positive index
# depends on the length of the subscripted sequence, which only the binding
# form knows: for a two-element pair ``pair[-1]`` is index ``1``, but for a
# one-element starred list (``fd, *rest = ...``) ``rest[-1]`` is index ``0``
# while ``rest[1]`` is out of range. Normalizing negatives onto positives at
# parse time would collide those cases, so equivalence is expanded at seed
# time instead (see :func:`_subscript_forms`).


def _subscript_index_text(raw: str) -> str:
    """Return the canonical integer text of a literal subscript index.

    Whitespace is stripped and the value is canonicalised by :func:`int`
    value without materialising it: ``+0``/``00``/``-0`` -> ``0``,
    ``+1``/``01`` -> ``1``, ``-01``/``- 1`` -> ``-1``, ``0_0`` -> ``0``,
    ``0_1``/``+0_1`` -> ``1``, ``-0_2`` -> ``-2``, and multi-digit
    magnitudes such as ``10``/``1_0`` stay ``10`` (so an out-of-range
    literal satisfies no seed). Underscores between digits are stripped
    before the leading zeros, so ``0_2`` -> ``2``. Stripping leading zeros
    directly also avoids the int-string digit limit on a contrived huge
    literal.
    """
    stripped = re.sub(r"\s+", "", raw).replace("_", "")
    sign = ""
    digits = stripped
    if digits[:1] in ("+", "-"):
        sign, digits = digits[0], digits[1:]
    digits = digits.lstrip("0") or "0"
    if digits == "0":
        return "0"
    return f"-{digits}" if sign == "-" else digits


def _subscript_forms(name: str, index: int, length: int) -> list[str]:
    """Return the canonical subscript forms naming element *index* of *name*.

    *name* holds *length* elements and element *index* (0-based) is named by
    the positive literal ``name[index]`` and by the negative literal
    ``name[index-length]`` (``pair[-1]`` for element 1 of a pair). The
    ``name[-0]`` spelling of element 0 needs no form of its own: it
    canonicalises to ``name[0]`` (see :func:`_subscript_index_text`), as do
    ``+0``/``00``/``0_0``. Forms for other elements (out-of-range or
    negative-overflow literals, by integer value) are not produced, so they
    satisfy no fd/path target.
    """
    return [f"{name}[{index}]", f"{name}[{index - length}]"]
_UNLINK_CALL_RE = re.compile(r"\b(?:os\.unlink|os\.remove)\s*\(\s*([^,)]*)")
_CLOSE_CALL_RE = re.compile(r"\bos\.close\s*\(\s*([^,)]*)")
_RMTREE_CALL_RE = re.compile(r"\brmtree\s*\(\s*([^,)]*)")
_UNLINK_METHOD_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\.unlink\s*\(")
_ASSIGNED_NAMES_RE = re.compile(
    r"[\[(]?\s*(\*?\s*[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*"
    r"(?:\s*,\s*\*?\s*[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)*)"
    r"\s*,?\s*[\])]?\s*(?::[^=]+)?=(?!=)"
)
_WITH_AS_RE = re.compile(r"\bwith\b.*\bas\s+([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)")
_WALRUS_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\s*:=(?!=)")
_FOR_TARGET_RE = re.compile(
    r"(?:async\s+)?for\s+[\[(]?\s*(\*?\s*[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*"
    r"(?:\s*,\s*\*?\s*[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)*)"
    r"\s*,?\s*[\])]?\s+in\s+"
)


def _target_names(expr: str) -> set[str]:
    """Return the identifiers (and dotted names) referenced by *expr*.

    Subscripted names with a literal integer subscript (``pair[0]``,
    ``pair[-1]``, ``pair[+1]``, ``pair[01]``, ``pair[0_1]``) are included in
    canonical
    integer form (see :func:`_subscript_index_text`), so a compound
    expression such as ``int(pair[+0])`` still names the fd
    target. Whether a canonical form names the fd or the path depends on the
    length of the subscripted sequence, which the binding form decides at
    seed time (see :func:`_subscript_forms`); an out-of-range form simply
    matches no seed.
    """
    names = set(_IDENTIFIER_RE.findall(expr)) | set(_DOTTED_RE.findall(expr))
    for match in _SUBSCRIPTED_NAME_SEARCH_RE.finditer(expr):
        names.add(f"{match.group(1)}[{_subscript_index_text(match.group(2))}]")
    return names


_ASSIGNED_LHS_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")


def _expr_target_names(expr: str) -> set[str]:
    """Return the target names referenced by a cleanup/alias expression.

    A bare identifier or dotted name (``tmpdir``, ``self.tmpdir``,
    ``fh.name``) contributes only itself: splitting a dotted name into its
    components would let ``other.tmpdir`` clean up a plain ``tmpdir``
    creation (and vice versa). A compound expression contributes every
    identifier and dotted name it contains, as :func:`_target_names` does.
    """
    stripped = expr.strip()
    if _ASSIGNED_LHS_RE.fullmatch(stripped):
        return {stripped}
    subscript_match = _SUBSCRIPTED_NAME_RE.match(stripped)
    if subscript_match is not None:
        return {f"{subscript_match.group(1)}[{_subscript_index_text(subscript_match.group(2))}]"}
    return _target_names(expr)


def _parse_target_list(text: str) -> list[tuple[str, bool]]:
    """Parse an assignment target list into ``(name, starred)`` pairs.

    *text* is the target-list group captured by ``_ASSIGNED_NAMES_RE``
    (plain, dotted, or starred targets separated by commas, e.g.
    ``fd, *rest``); a leading ``*`` (spaced or not) marks a starred target.
    """
    targets: list[tuple[str, bool]] = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        starred = part.startswith("*")
        if starred:
            part = part[1:].strip()
        name_match = _ASSIGNED_LHS_RE.match(part)
        if name_match is not None:
            targets.append((name_match.group(0), starred))
    return targets


def _assignment_levels(content: str) -> list[list[tuple[str, bool]]]:
    """Return the target list of each assignment level in a chained assignment.

    ``fd, *rest = x = tempfile.mkstemp()`` yields ``[[(fd, False), (rest,
    True)], [(x, False)]]``. The chain stops at a comparison (``==``) or an
    augmented assignment, mirroring :func:`_assigned_names`.
    """
    levels: list[list[tuple[str, bool]]] = []
    remaining = content.lstrip()
    while True:
        match = _ASSIGNED_NAMES_RE.match(remaining)
        if match is None:
            break
        levels.append(_parse_target_list(match.group(1)))
        remaining = remaining[match.end() :]
        if remaining.lstrip().startswith("="):
            break
    return levels


def _assignment_rhs(content: str) -> str:
    """Return the right-hand-side text of an assignment line.

    For a chained assignment the text after the final level's ``=`` is
    returned (``fd, path = x, y = pair`` -> ``pair``), so later chain
    targets are not mistaken for operands of the assignment. A line with
    no recognisable assignment level falls back to the text after the
    first ``=`` (or ``""`` when there is none).
    """
    remaining = content.lstrip()
    matched = False
    while True:
        match = _ASSIGNED_NAMES_RE.match(remaining)
        if match is None:
            break
        matched = True
        remaining = remaining[match.end() :]
        if remaining.lstrip().startswith("="):
            break
    if matched:
        return remaining
    return content.split("=", 1)[1] if "=" in content else ""


def _for_target_list(content: str) -> list[tuple[str, bool]]:
    """Parse a ``for`` statement's target list into ``(name, starred)`` pairs.

    ``for fd, *rest in [tempfile.mkstemp()]:`` yields ``[(fd, False), (rest,
    True)]``; parenthesised and list-bracket targets are included. Returns
    ``[]`` when *content* does not start with a ``for`` statement (a
    comprehension target is not a statement binding and is not matched).
    """
    match = _FOR_TARGET_RE.match(content.lstrip())
    if match is None:
        return []
    return _parse_target_list(match.group(1))


def _for_iterable_text(content: str) -> str:
    """Return the iterable text of a ``for`` statement (after ``in``)."""
    stripped = content.lstrip()
    match = _FOR_TARGET_RE.match(stripped)
    return stripped[match.end() :] if match is not None else ""


def _compute_starred_lengths(
    targets: list[tuple[str, bool]], total: int = 2
) -> dict[str, int]:
    """Return a dict mapping starred target names to their list lengths.

    The unpacked value has *total* elements. A starred target collects the
    elements left over by the plain targets around it.
    """
    starred_positions = [i for i, (_, starred) in enumerate(targets) if starred]
    if not starred_positions:
        return {}
    star = starred_positions[0]
    plain_count = len(targets) - 1
    star_length = total - plain_count
    if star_length < 0:
        return {}
    star_name = targets[star][0]
    return {star_name: star_length}


def _is_tuple_unpacking(content: str) -> bool:
    """Return True if *content* uses tuple unpacking syntax (trailing comma)."""
    # Match assignment target with trailing comma: ``p, = ...`` or ``(p,) = ...``
    if re.match(r"^[\s\(]*\*?\s*[A-Za-z_][A-Za-z0-9_]*\s*,\s*[\)\s]", content.lstrip()):
        return True
    # Match for-loop target with trailing comma: ``for p, in ...``
    if re.match(r"for\s+[\s\(]*\*?\s*[A-Za-z_][A-Za-z0-9_]*\s*,\s*[\)\s]", content.lstrip()):
        return True
    return False


def _element_seeds_for_level(
    targets: list[tuple[str, bool]], element: int, total: int = 2
) -> list[str]:
    """Return the cleanup seeds of a target list for one unpacked element.

    The unpacked value has *total* elements (the ``mkstemp()`` pair). A plain
    target in position *element* is its own seed; a single plain target holds
    the whole value, so its subscript forms (``pair[0]``/``pair[-2]`` for the
    fd, ``pair[1]``/``pair[-1]`` for the path) are the seeds. A starred target
    collects the elements left over by the plain targets around it: with
    ``total`` elements its list length is ``total - (plain targets)``, so
    ``fd, *rest`` makes ``rest[0]``/``rest[-1]`` the path seeds (``rest[-0]``/
    ``rest[+0]``/``rest[00]``/``rest[0_0]`` canonicalise to ``rest[0]``),
    ``*rest, path`` makes them the fd seeds, ``*rest,`` makes the pair
    subscripts the seeds, and a starred target with no elements left
    (``a, *rest, path``) seeds nothing. A level with more plain/starred
    targets than elements cannot unpack a *total*-element value and seeds
    nothing.
    """
    if not targets:
        return []
    starred_positions = [i for i, (_, starred) in enumerate(targets) if starred]
    if not starred_positions:
        if len(targets) == 1:
            return _subscript_forms(targets[0][0], element, total)
        return [targets[element][0]] if element < len(targets) else []
    star = starred_positions[0]
    plain_count = len(targets) - 1
    star_length = total - plain_count
    if star_length < 0:
        return []
    before = star
    after = len(targets) - 1 - star
    if element < before:
        return [targets[element][0]]
    if element >= total - after:
        return [targets[star + 1 + (element - (total - after))][0]]
    if star_length == 0:
        return []
    return _subscript_forms(targets[star][0], element - before, star_length)


def _assigned_names(content: str) -> list[str]:
    """Return the names assigned by a simple assignment (or walrus) line.

    Assignment targets (plain, dotted, or tuple-unpacked) come first; a
    walrus target anywhere on the line (``x = (tmpdir := ...)`` binds both
    ``x`` and ``tmpdir``) is appended when not already present.

    Chained assignments (``x = y = tempfile.mkstemp()``) bind every target
    in the chain to the same value; all targets are returned. A starred
    unpacking target (``fd, *rest = ...``) contributes its plain name. A
    ``for`` statement target (``for fd, path in ...``) likewise contributes
    its names when the line is not an assignment.
    """
    names = [
        name for level in _assignment_levels(content) for name, _ in level
    ]
    if not names:
        names = [name for name, _ in _for_target_list(content)]
    walrus_match = _WALRUS_RE.search(content)
    if walrus_match is not None and walrus_match.group(1) not in names:
        names.append(walrus_match.group(1))
    return names


def _expand_creation_targets(
    lines: list[tuple[int, str, str]], idx: int, seeds: list[str],
    starred_lengths: dict[str, int] | None = None
) -> set[str]:
    """Expand *seeds* with ``.name`` forms and later aliases of the seeded names.

    A ``NamedTemporaryFile`` created with ``delete=False`` is usually cleaned
    up through a name derived from the file object (``fh.name``, or a variable
    assigned from it such as ``path = fh.name``), so each seed also contributes
    its ``.name`` form and any later assignment whose right-hand side
    references a known target contributes its left-hand names (transitively).

    A subscripted seed (``pair[0]``/``pair[-2]`` from a single-variable
    ``mkstemp()``, or ``rest[0]``/``rest[-1]`` from a starred unpacking)
    also carries its canonical subscript through later whole-value aliases
    (``alias = pair`` contributes ``alias[0]`` and ``alias[-2]``) and through
    a later unpacking of the value (``fd, path = pair`` contributes only
    ``fd`` to the fd targets; ``fd, *rest = pair`` contributes ``fd`` there
    and the ``rest[...]`` path forms to the path targets; a later ``for``
    unpacking, ``for fd, path in [pair]:``, contributes the same way). Every
    level of a later chained assignment is classified the same way
    (``fd, path = alias = pair`` contributes ``fd``/``path`` and the
    ``alias[...]`` subscript forms; ``alias = fd, path = pair`` and
    ``fd, path = x, y = pair`` likewise seed every level, and a whole-pair
    alias level is registered so a still later ``alias2 = alias`` carries
    its subscripts through). A later unpacking
    maps a canonical subscript onto the pair element it names for a
    two-element whole (``-2``/``0`` -> fd, ``-1``/``1`` -> path; ``-0``/``+0``/
    ``00``/``0_0`` canonicalise to ``0``);
    unpacking a shorter starred list again is left to flag safely.
    """
    if starred_lengths is None:
        starred_lengths = {}
    targets: set[str] = set()
    subscript_by_whole: dict[str, set[str]] = {}
    for name in seeds:
        subscript_match = _SUBSCRIPTED_NAME_RE.match(name)
        if subscript_match is not None:
            # Canonicalise the seed itself so a ``-0``/``+0``/``00`` spelling
            # (should one ever be produced) collapses onto ``[0]`` exactly
            # like a cleanup expression naming it does.
            digit = _subscript_index_text(subscript_match.group(2))
            canonical = f"{subscript_match.group(1)}[{digit}]"
            targets.add(canonical)
            targets.add(f"{canonical}.name")
            subscript_by_whole.setdefault(subscript_match.group(1), set()).add(digit)
        else:
            targets.add(name)
            targets.add(f"{name}.name")
    changed = True
    while changed:
        changed = False
        for _, content, _ in lines[idx + 1 :]:
            lhs = _assigned_names(content)
            if not lhs:
                continue
            levels = _assignment_levels(content)
            for_targets = _for_target_list(content) if not levels else []
            if for_targets:
                levels = [for_targets]
                rhs = _for_iterable_text(content)
            else:
                rhs = _assignment_rhs(content)
            rhs_names = _expr_target_names(rhs)
            additions: set[str] = set()
            if rhs_names & targets:
                for name in lhs:
                    additions.update((name, f"{name}.name"))
            whole_matches = [
                (whole, digit)
                for whole, digits in subscript_by_whole.items()
                if whole in rhs_names
                for digit in digits
            ]
            if whole_matches:
                for whole, digit in whole_matches:
                    # Determine the length of the value being unpacked.
                    # For a starred target, use its known length; for a whole-pair
                    # alias, default to 2 (the mkstemp pair).
                    whole_length = starred_lengths.get(whole, 2)
                    # The digit represents an element index in the whole value.
                    # Convert to a 0-based element index within [0, whole_length).
                    element = int(digit) % whole_length
                    # Classify every level of a chained assignment the way
                    # a (creation-line) assignment level is classified: an
                    # unpacking level seeds its element names, and a single
                    # plain level holds the whole pair, so its subscript
                    # forms are seeds (``fd, path = alias = pair`` seeds
                    # ``alias[0]``/``alias[1]`` alongside ``fd``/``path``;
                    # ``alias = fd, path = pair`` seeds ``alias[...]``
                    # alongside ``fd``/``path``, never ``fd[...]``).
                    for level in levels or [[]]:
                        is_unpacking = len(level) >= 2 or any(
                            starred for _, starred in level
                        )
                        # Also treat single-target tuple unpacking (``p, = rest``)
                        # as an unpacking when the RHS is a starred target.
                        if not is_unpacking and len(level) == 1 and not any(
                            starred for _, starred in level
                        ):
                            if whole in starred_lengths and _is_tuple_unpacking(content):
                                is_unpacking = True
                        if is_unpacking:
                            for seed in _element_seeds_for_level(level, element, whole_length):
                                additions.update((seed, f"{seed}.name"))
                                # If this is a single-element unpacking of a length-1
                                # starred target, the target receives the element
                                # directly (not as a subscript). Track its length as 1.
                                if whole_length == 1 and len(level) == 1 and not any(
                                    starred for _, starred in level
                                ):
                                    target_name = level[0][0]
                                    starred_lengths[target_name] = 1
                        else:
                            whole_names = (
                                [name for name, _ in level]
                                if level
                                else lhs
                            )
                            for name in whole_names:
                                known = subscript_by_whole.setdefault(name, set())
                                if digit not in known:
                                    known.add(digit)
                                    changed = True
                                additions.update(
                                    (f"{name}[{digit}]", f"{name}[{digit}].name")
                                )
            # Update starred_lengths for new starred targets created in this level.
            for level in levels:
                new_starred = _compute_starred_lengths(level, whole_length if whole_matches else 2)
                for name, length in new_starred.items():
                    starred_lengths[name] = length
            for candidate in additions:
                if candidate not in targets:
                    targets.add(candidate)
                    changed = True
    return targets


def _creation_targets(
    lines: list[tuple[int, str, str]], idx: int
) -> tuple[set[str], set[str], set[str]]:
    """Return cleanup targets for a creation line: all, fd, and path targets.

    Targets come from the assignment (``tmpdir = ...``, ``fd, path = ...``,
    an attribute target such as ``self.tmpdir = ...``, or a walrus binding
    such as ``(tmpdir := ...)`` -- including a walrus inside an assignment,
    ``x = (tmpdir := ...)``, which binds both names), a ``for`` target
    (``for fd, path in [tempfile.mkstemp()]:``, classified exactly like the
    assignment target list it is), or the
    ``with ... as fh`` binding on the creation line (an attribute binding
    such as ``as self.fh`` included), expanded with ``.name`` forms and
    later aliases. For a ``mkstemp()`` tuple unpacking the fd and path
    targets are kept distinct, so a swapped
    ``os.close(path)``/``os.unlink(fd)`` pair does not count as cleanup.
    For a single-target ``mkstemp()`` (``pair = tempfile.mkstemp()``,
    ``(pair := tempfile.mkstemp())``, or ``x = (pair :=
    tempfile.mkstemp())``, which binds both names to the same pair) the
    subscripted forms ``pair[0]`` (the fd) and ``pair[1]`` (the path) --
    carried through whole-pair aliases and a later unpacking -- are kept
    distinct from each other and from the bare name ``pair``, which cleans
    neither. The equivalent negative literals ``pair[-2]`` (fd) and
    ``pair[-1]`` (path), including spaced forms, are seeded alongside the
    positive forms, and integer spellings canonicalise by value
    (``pair[+0]``/``pair[00]``/``pair[-0]``/``pair[0_0]`` are ``pair[0]``;
    ``pair[+1]``/``pair[01]``/``pair[0_1]`` are ``pair[1]``; ``pair[-01]`` is
    ``pair[-1]``; ``pair[-0_2]`` is ``pair[-2]``); a non-literal subscript
    (``pair[i]``) or an out-of-range literal by value (``pair[2]``,
    ``pair[+2]``, ``pair[10]``, ``pair[1_0]``, ``pair[0_2]``, ``pair[-3]``)
    satisfies neither target. A starred
    unpacking target collects the elements the plain targets leave over:
    ``fd, *rest = ...`` makes ``rest[0]``/``rest[-1]`` the path
    (``rest[-0]``/``rest[+0]``/``rest[00]``/``rest[0_0]`` canonicalise to
    ``rest[0]``; ``rest[+1]``/``rest[01]``/``rest[0_1]``/``rest[1_0]``/
    ``rest[-2]`` satisfy neither), ``*rest, path = ...``
    makes them the fd, ``*rest, = ...`` holds the whole pair, and a starred
    target left with no elements (``a, *rest, path = ...``) seeds nothing.
    Every level of a chained assignment is classified the same way, and a
    walrus name that is not itself an unpacking target binds the whole pair.
    """
    content = lines[idx][1]
    lhs = _assigned_names(content)
    if not lhs:
        walrus_match = _WALRUS_RE.search(content)
        if walrus_match is not None:
            lhs = [walrus_match.group(1)]
        else:
            with_match = _WITH_AS_RE.search(content.lstrip())
            lhs = [with_match.group(1)] if with_match is not None else []
    targets = _expand_creation_targets(lines, idx, lhs)
    levels = _assignment_levels(content)
    if not levels:
        for_targets = _for_target_list(content)
        levels = [for_targets] if for_targets else []
    # Compute starred target lengths from the creation line's levels.
    starred_lengths: dict[str, int] = {}
    for level in levels:
        starred_lengths.update(_compute_starred_lengths(level))
    fd_seeds: list[str] = []
    path_seeds: list[str] = []
    level_names = {name for level in levels for name, _ in level}
    for level in levels:
        fd_seeds.extend(_element_seeds_for_level(level, 0))
        path_seeds.extend(_element_seeds_for_level(level, 1))
    for walrus_name in _WALRUS_RE.findall(content):
        if walrus_name not in level_names:
            fd_seeds.extend(_subscript_forms(walrus_name, 0, 2))
            path_seeds.extend(_subscript_forms(walrus_name, 1, 2))
    if not levels and lhs:
        # Walrus-only or ``with ... as`` binding: the name holds the whole
        # value, as a single-target assignment would.
        for name in lhs:
            fd_seeds.extend(_subscript_forms(name, 0, 2))
            path_seeds.extend(_subscript_forms(name, 1, 2))
    if levels or lhs:
        fd_targets = _expand_creation_targets(lines, idx, fd_seeds, starred_lengths)
        path_targets = _expand_creation_targets(lines, idx, path_seeds, starred_lengths)
    else:
        fd_targets = targets
        path_targets = targets
    return targets, fd_targets, path_targets


def _cleanup_targets_in_line(content: str) -> dict[str, set[str]]:
    """Return the cleanup kinds in a ``finally`` line and their target names.

    Kinds are ``"unlink"`` (``os.unlink``/``os.remove``/``.unlink()``),
    ``"close"`` (``os.close``), and ``"rmtree"`` (``rmtree``). Target names are
    the identifiers in the call's first argument (or the receiver for a
    ``.unlink()`` method call).
    """
    kinds: dict[str, set[str]] = {}
    for match in _UNLINK_CALL_RE.finditer(content):
        kinds.setdefault("unlink", set()).update(_expr_target_names(match.group(1)))
    method_match = _UNLINK_METHOD_RE.search(content)
    if method_match is not None and method_match.group(1) != "os":
        receiver = method_match.group(1)
        targets = {receiver, receiver.split(".")[0]}
        kinds.setdefault("unlink", set()).update(targets)
    elif ".unlink(" in content and "unlink" not in kinds:
        prefix = content.split(".unlink(", 1)[0]
        targets = _target_names(prefix) - {"os"}
        if targets:
            kinds.setdefault("unlink", set()).update(targets)
    for match in _CLOSE_CALL_RE.finditer(content):
        kinds.setdefault("close", set()).update(_expr_target_names(match.group(1)))
    for match in _RMTREE_CALL_RE.finditer(content):
        kinds.setdefault("rmtree", set()).update(_expr_target_names(match.group(1)))
    return kinds


def _creation_call_count(content: str) -> int:
    """Return how many guarded temp-creation calls *content* contains."""
    return (
        len(_MKDTEMP_RE.findall(content))
        + len(_MKSTEMP_RE.findall(content))
        + len(_DELETE_FALSE_RE.findall(content))
    )


def _finally_cleanup_targets(
    lines: list[tuple[int, str, str]],
) -> dict[int, dict[str, set[str]]]:
    """Map each line inside a ``try`` to the cleanup targets its ``finally`` cleans.

    The value maps each cleanup kind to the target names cleaned by the
    enclosing ``finally`` bodies. Targets from every enclosing ``finally``
    body are unioned per kind, so an outer ``finally`` can clean up an inner
    creation. Lines outside any ``try`` map to an empty dict.

    A ``try`` that opens a ``for`` body also credits the ``for`` line itself:
    a creation on that line (``for fd, path in [tempfile.mkstemp()]:``) is
    bound by the loop header and then immediately protected by the body's
    first statement, so the ``finally`` cleans that iteration's target.
    The credit is withheld when any other statement precedes the ``try`` in
    the body (the resource sits unprotected until the ``try`` is entered) or
    when the ``for`` line creates more than one resource (later ones are
    created eagerly, before earlier iterations have cleaned up).
    """
    cleanup: dict[int, dict[str, set[str]]] = {}
    i = 0
    n = len(lines)
    while i < n:
        indent, content, _ = lines[i]
        if content.lstrip().startswith("try:"):
            j = i + 1
            finally_idx = None
            while j < n:
                jndent, jcontent, _ = lines[j]
                if jndent < indent:
                    break
                if jndent == indent and jcontent.lstrip().startswith("finally:"):
                    finally_idx = j
                    break
                j += 1
            if finally_idx is not None:
                kinds: dict[str, set[str]] = {}
                for k in range(finally_idx + 1, n):
                    kndent, kcontent, _ = lines[k]
                    if kndent <= indent:
                        break
                    for kind, targets in _cleanup_targets_in_line(kcontent).items():
                        kinds.setdefault(kind, set()).update(targets)
                for k in range(i + 1, finally_idx):
                    kndent, _, _ = lines[k]
                    if kndent > indent:
                        per_line = cleanup.setdefault(k, {})
                        for kind, targets in kinds.items():
                            per_line.setdefault(kind, set()).update(targets)
                for_idx = i - 1
                while for_idx >= 0 and (
                    not lines[for_idx][1].strip()
                    or lines[for_idx][1].lstrip().startswith("#")
                ):
                    for_idx -= 1
                if for_idx >= 0:
                    for_indent, for_content, _ = lines[for_idx]
                    if (
                        for_indent < indent
                        and _for_target_list(for_content)
                        and _creation_call_count(for_content) == 1
                    ):
                        per_line = cleanup.setdefault(for_idx, {})
                        for kind, targets in kinds.items():
                            per_line.setdefault(kind, set()).update(targets)
        i += 1
    return cleanup


def _kind_cleans_target(
    cleanup_for_line: dict[str, set[str]], kind: str, targets: set[str]
) -> bool:
    """Return whether *kind* cleanup in the ``finally`` cleans *targets*.

    The cleanup must name the created resource's own variable (or an alias /
    ``.name`` form of it). An anonymous creation has no targets -- its
    path/fd was discarded, so no ``finally`` variable can actually clean it
    up -- and is never counted as cleaned, even when the ``finally`` performs
    a cleanup of the right kind on some other variable.
    """
    if kind not in cleanup_for_line:
        return False
    return bool(cleanup_for_line[kind] & targets)


def hermeticity_violations(docstring: str) -> list[str]:
    """Return doctest example lines that use a shared or leaking temp path.

    Only lines that are part of a doctest example (``>>>``/``...`` prompts)
    are inspected; prose mentioning a temp helper is not a violation. A line
    is a violation when it builds a path from ``tempfile.gettempdir()`` or
    assigns a literal ``"/tmp/..."`` path.

    A line that creates a resource with ``mkdtemp()``, creates a tempfile
    with ``delete=False``, or calls ``mkstemp()`` is a violation unless it
    sits inside the ``try`` whose ``finally`` body actually cleans up the
    created resource *by its own variable*: ``mkdtemp()`` needs a ``rmtree``
    cleanup of the assigned directory variable in the ``finally``,
    ``delete=False`` needs an ``os.unlink``/``os.remove``/``.unlink()``
    cleanup of the created file's name -- the assignment target (plain, an
    attribute target, walrus-bound, or a ``for`` target), its ``.name``
    attribute, or a
    variable assigned from either -- in the ``finally``, and ``mkstemp()``
    needs both ``os.close`` of its fd variable and ``os.unlink``/``os.remove``
    of its path variable in the ``finally`` (the tuple targets are kept
    distinct, and for a single variable holding the pair ``pair[0]`` is the
    fd target and ``pair[1]`` the path target -- carried through whole-pair
    aliases and a later unpacking, with the equivalent negative literals
    ``pair[-2]``/``pair[-1]`` seeded alongside and integer-value spellings
    (``pair[+0]``/``pair[00]``/``pair[-0]``/``pair[0_0]``,
    ``pair[+1]``/``pair[01]``/``pair[0_1]``)
    canonicalised onto them -- while bare
    ``pair`` cleans neither, so swapped ones do not count; a starred
    unpacking target is seeded by the elements it collects, e.g.
    ``fd, *rest = ...`` makes ``rest[0]``/``rest[-1]`` the path target and
    ``*rest, path = ...`` makes them the fd target, with ``rest[1]``/
    ``rest[-2]`` out of range for a one-element starred list). A
    ``finally`` that cleans up some *other* variable does not exempt the
    line. A creation on a ``for`` line itself
    (``for fd, path in [tempfile.mkstemp()]:``) is exempt only when the
    ``try`` is the first statement of the loop body -- no executed statement
    intervenes between the header binding the target and entering the
    ``try``, so the ``finally`` cleans that iteration's resource; a ``try``
    after a preceding body statement, or nested under another statement in
    the body, does not exempt it, and neither does a ``for`` line creating
    more than one resource (later ones are created eagerly, before earlier
    iterations clean up, so an abort leaks them). A creation with no
    statically determinable variable (an anonymous
    call, whose path/fd was discarded) is always flagged: no ``finally``
    cleanup can name the discarded resource, so a kind-matching cleanup of
    some other variable cannot rescue it. Success-path-only removal leaks
    when the example fails before reaching it, so cleanup must be in a
    ``finally`` clause that encloses the creation. A ``finally`` that exists
    but does not clean up the specific resource does not exempt the line.
    Lines outside any ``try``/``finally`` are always flagged. The preferred
    pattern is a per-example :class:`tempfile.TemporaryDirectory`, or a
    ``NamedTemporaryFile`` left at its default ``delete=True`` so the context
    manager removes it on close; an example that truly needs a raw descriptor
    opens one explicitly inside a ``TemporaryDirectory`` (``os.open``) and
    closes it in a ``finally`` clause.
    """
    examples: list[tuple[int, str, str]] = []
    for raw in docstring.splitlines():
        stripped = raw.strip()
        if stripped.startswith((">>>", "...")):
            content = stripped[3:]
            if content.startswith(" "):
                content = content[1:]
            examples.append((len(content) - len(content.lstrip()), content, stripped))
    if not examples:
        return []
    cleanup = _finally_cleanup_targets(examples)
    violations: list[str] = []
    for idx, (_, content, original) in enumerate(examples):
        if "gettempdir()" in content or re.search(r'["\']/tmp/', content):
            violations.append(original)
        elif _MKDTEMP_RE.search(content):
            targets, _, _ = _creation_targets(examples, idx)
            if not _kind_cleans_target(cleanup.get(idx, {}), "rmtree", targets):
                violations.append(original)
        elif _DELETE_FALSE_RE.search(content):
            targets, _, _ = _creation_targets(examples, idx)
            if not _kind_cleans_target(cleanup.get(idx, {}), "unlink", targets):
                violations.append(original)
        elif _MKSTEMP_RE.search(content):
            _, fd_targets, path_targets = _creation_targets(examples, idx)
            for_line = cleanup.get(idx, {})
            if not _kind_cleans_target(
                for_line, "close", fd_targets
            ) or not _kind_cleans_target(for_line, "unlink", path_targets):
                violations.append(original)
    return violations


_ENVIRON_ASSIGN_RE = re.compile(r"""\benviron\s*\[\s*["']([^"']+)["']\s*\]\s*(?::=|\|=|=(?!=))""")
_ENVIRON_ANY_ASSIGN_RE = re.compile(r"\benviron\s*\[[^\]]+\]\s*(?::=|\|=|=(?!=))")
_ENVIRON_DELETE_RE = re.compile(
    r"""\bdel\b.*?\benviron\s*\[\s*["']([^"']+)["']\s*\]"""
    r"""|\benviron\.pop\s*\(\s*["']([^"']+)["']"""
    r"""|\b(?:unset_env|unset_env_var|unsetenv)\s*\(\s*["']([^"']+)["']"""
)
_ENVIRON_SET_RE = re.compile(
    r"""\benviron\.setdefault\s*\(\s*["']([^"']+)["']"""
    r"""|\b(?:set_env_var|ensure_env|set_env|putenv)\s*\(\s*["']([^"']+)["']"""
)
_ENVIRON_UPDATE_RE = re.compile(r"\benviron\.update\s*\((.*)")
_ENVIRON_KEY_RE = re.compile(r"""["']([^"']+)["']\s*:""")
_PATCH_DICT_ENVIRON_RE = re.compile(r"\bpatch\.dict\s*\(\s*(?:os\.)?environ\b")


def _environ_mutation(content: str) -> tuple[str, set[str]] | None:
    """Classify an example line's ``os.environ`` mutation, if any.

    Returns ``("delete", vars)`` for a removal (``del``/``pop``/
    ``unset_env*``/``unsetenv``), ``("set", vars)`` for a named assignment,
    ``environ.update``/``setdefault``, or a mutating helper, ``("clear",
    set())`` for ``environ.clear()``, and ``("any", set())`` for a mutation
    whose variable cannot be named statically. ``None`` means the line does
    not mutate ``os.environ``.
    """
    if "environ.clear()" in content:
        return ("clear", set())
    delete = _ENVIRON_DELETE_RE.search(content)
    if delete is not None:
        var = next(group for group in delete.groups() if group is not None)
        return ("delete", {var})
    assign = _ENVIRON_ASSIGN_RE.search(content)
    if assign is not None:
        return ("set", {assign.group(1)})
    setter = _ENVIRON_SET_RE.search(content)
    if setter is not None:
        var = next(group for group in setter.groups() if group is not None)
        return ("set", {var})
    update = _ENVIRON_UPDATE_RE.search(content)
    if update is not None:
        keys = set(_ENVIRON_KEY_RE.findall(update.group(1)))
        return ("set", keys) if keys else ("any", set())
    if _ENVIRON_ANY_ASSIGN_RE.search(content) is not None:
        return ("any", set())
    return None


def _patch_dict_scoped_lines(
    lines: list[tuple[int, str, str]],
) -> set[int]:
    """Return indices of lines lexically inside a ``patch.dict(os.environ)``
    ``with`` block.

    A ``with patch.dict(os.environ, ...)`` line scopes every following
    example line indented deeper than the ``with`` itself, until a line
    dedents back to (or past) the ``with`` level. Mutations elsewhere in
    the docstring are not covered by the block.
    """
    scoped: set[int] = set()
    for i, (indent, content, _) in enumerate(lines):
        stripped = content.lstrip()
        if not (stripped.startswith("with ") or stripped.startswith("async with ")):
            continue
        if _PATCH_DICT_ENVIRON_RE.search(content) is None:
            continue
        for k in range(i + 1, len(lines)):
            kndent, _, _ = lines[k]
            if kndent <= indent:
                break
            scoped.add(k)
    return scoped


def _finally_environ_restored_vars(
    lines: list[tuple[int, str, str]],
) -> tuple[dict[int, set[str]], set[int]]:
    """Map each line inside a ``try`` to the variable names its enclosing
    ``finally`` bodies touch, and return the ``finally``-body line indices.

    Variables from every enclosing ``finally`` body are unioned, so an
    outer ``finally`` can restore an inner mutation. Lines in a
    ``finally`` body are the restoration lines themselves and are returned
    separately so they are not flagged as unpaired mutations.
    """
    restored: dict[int, set[str]] = {}
    finally_body: set[int] = set()
    i = 0
    n = len(lines)
    while i < n:
        indent, content, _ = lines[i]
        if content.lstrip().startswith("try:"):
            j = i + 1
            finally_idx = None
            while j < n:
                jndent, jcontent, _ = lines[j]
                if jndent < indent:
                    break
                if jndent == indent and jcontent.lstrip().startswith("finally:"):
                    finally_idx = j
                    break
                j += 1
            if finally_idx is not None:
                body: list[int] = []
                for k in range(finally_idx + 1, n):
                    kndent, _, _ = lines[k]
                    if kndent <= indent:
                        break
                    body.append(k)
                    finally_body.add(k)
                restored_vars: set[str] = set()
                for k in body:
                    mutation = _environ_mutation(lines[k][1])
                    if mutation is not None:
                        restored_vars.update(mutation[1])
                for k in range(i + 1, finally_idx):
                    kndent, _, _ = lines[k]
                    if kndent > indent:
                        restored.setdefault(k, set()).update(restored_vars)
        i += 1
    return restored, finally_body


def environ_mutation_violations(docstring: str) -> list[str]:
    """Return doctest example lines that mutate ``os.environ`` without restoring it.

    Only lines that are part of a doctest example (``>>>``/``...`` prompts)
    are inspected. A mutation is safe only when it sits lexically inside a
    ``with patch.dict(os.environ, ...)`` block (the context manager restores
    the previous environment on exit, even if the example fails), or when
    it sits inside the ``try`` whose ``finally`` body removes/restores that
    same variable (``del os.environ[...]``, ``os.environ.pop(...)``, or
    ``unset_env``/``unset_env_var`` in the ``finally``). Restoration counts
    are unioned across enclosing ``try`` constructs. A ``patch.dict`` block
    elsewhere in the docstring, or a success-path-only removal, does not
    exempt a mutation: a failed example never reaches the latter, and the
    former does not enclose the mutation. Deleting a variable the example
    did not restore from a ``finally`` (or patch) is itself a violation,
    because it destroys a value the host process may have defined.
    ``environ.clear()`` is flagged unless it sits inside a ``patch.dict``
    block, because ``finally`` restoration via ``clear()`` followed by an
    update is not reconstructed here. Lines in a ``finally`` body are the
    restoration lines themselves and are exempt.
    """
    examples: list[tuple[int, str, str]] = []
    for raw in docstring.splitlines():
        stripped = raw.strip()
        if stripped.startswith((">>>", "...")):
            content = stripped[3:]
            if content.startswith(" "):
                content = content[1:]
            examples.append((len(content) - len(content.lstrip()), content, stripped))
    if not examples:
        return []
    patch_scoped = _patch_dict_scoped_lines(examples)
    restored, finally_body = _finally_environ_restored_vars(examples)
    violations: list[str] = []
    for idx, (_, content, original) in enumerate(examples):
        mutation = _environ_mutation(content)
        if mutation is None:
            continue
        kind, variables = mutation
        if kind == "clear":
            if idx not in patch_scoped:
                violations.append(original)
            continue
        if idx in patch_scoped or idx in finally_body:
            continue
        if kind == "delete" or kind == "any":
            violations.append(original)
            continue
        if not variables.issubset(restored.get(idx, set())):
            violations.append(original)
    return violations


_PROCESS_STATE_KIND_RES: dict[str, re.Pattern[str]] = {
    "cwd": re.compile(r"\b(?:chdir|fchdir)\s*\("),
    "sys.path": re.compile(
        r"\bsys\.path\.(?:insert|append|remove|pop|extend|clear)\s*\("
        r"|\bsys\.path\s*(?:=(?!=)|\[)"
    ),
    "settrace": re.compile(r"\bsettrace\s*\("),
    "setprofile": re.compile(r"\bsetprofile\s*\("),
    "setrecursionlimit": re.compile(r"\bsetrecursionlimit\s*\("),
    "set_int_max_str_digits": re.compile(r"\bset_int_max_str_digits\s*\("),
    "setswitchinterval": re.compile(r"\bsetswitchinterval\s*\("),
    "umask": re.compile(r"\bos\.umask\s*\("),
    "signal.signal": re.compile(r"\bsignal\.signal\s*\("),
    "locale.setlocale": re.compile(r"\blocale\.setlocale\s*\("),
    "threading.stack_size": re.compile(r"\bthreading\.stack_size\s*\("),
    "socket.setdefaulttimeout": re.compile(r"\bsocket\.setdefaulttimeout\s*\("),
}
_PROCESS_STATE_MUTATION_RE = re.compile(
    "|".join(f"(?:{pattern.pattern})" for pattern in _PROCESS_STATE_KIND_RES.values())
)


def _process_state_kinds(content: str) -> set[str]:
    """Return the process-state variables mutated by an example line."""
    if _PROCESS_STATE_MUTATION_RE.search(content) is None:
        return set()
    return {
        kind
        for kind, pattern in _PROCESS_STATE_KIND_RES.items()
        if pattern.search(content)
    }


def global_state_mutation_violations(docstring: str) -> list[str]:
    """Return doctest example lines that mutate process-global state.

    Only lines that are part of a doctest example (``>>>``/``...`` prompts)
    are inspected; prose mentioning a mutator is not a violation. A call
    that changes the working directory (``chdir``/``fchdir``), ``sys.path``
    (``sys.path.insert``/``append``/``remove``/``pop``/``extend``/``clear``
    or an assignment to ``sys.path`` or one of its items), the trace
    function (``settrace``), the profile function (``setprofile``), the
    recursion limit (``setrecursionlimit``), the int-to-string digit limit
    (``set_int_max_str_digits``), or the thread switch interval
    (``setswitchinterval``) is a violation unless the mutation sits inside
    the ``try`` whose ``finally`` restores that specific state variable:
    mutations lexically inside a ``try``/``finally`` construct are exempted
    only when the matching ``finally`` body mutates the same variable back
    (``chdir``/``fchdir`` share the working-directory variable, so either
    one restores the other; any ``sys.path`` mutation restores ``sys.path``).
    A mutation of a variable the ``finally`` does not restore, a mutation
    after the construct, or a mutation outside any ``try`` leaks into every
    later example and is flagged. Restoration in ``finally``-body lines
    themselves is exempted, because those lines are the restoration calls
    and always execute. Success-path-only restoration never runs when an
    example fails, so the mutated state leaks into every later example
    (and, for ``chdir``, can strand the process in a deleted directory).
    """
    examples: list[tuple[int, str, str]] = []
    for raw in docstring.splitlines():
        stripped = raw.strip()
        if stripped.startswith((">>>", "...")):
            content = stripped[3:]
            if content.startswith(" "):
                content = content[1:]
            examples.append((len(content) - len(content.lstrip()), content, stripped))
    if not examples:
        return []
    exempt: set[int] = set()
    restored: dict[int, set[str]] = {}
    i = 0
    n = len(examples)
    while i < n:
        indent, content, _ = examples[i]
        stripped_content = content.lstrip()
        if stripped_content.startswith("try:"):
            j = i + 1
            finally_idx = None
            while j < n:
                jndent, jcontent, _ = examples[j]
                if jndent < indent:
                    break
                if jndent == indent and jcontent.lstrip().startswith("finally:"):
                    finally_idx = j
                    break
                j += 1
            if finally_idx is not None:
                finally_body: list[int] = []
                for k in range(finally_idx + 1, n):
                    kndent, _, _ = examples[k]
                    if kndent <= indent:
                        break
                    finally_body.append(k)
                    exempt.add(k)
                restored_kinds: set[str] = set()
                for k in finally_body:
                    restored_kinds.update(_process_state_kinds(examples[k][1]))
                for k in range(i + 1, finally_idx):
                    kndent, _, _ = examples[k]
                    if kndent > indent:
                        restored.setdefault(k, set()).update(restored_kinds)
        i += 1
    violations: list[str] = []
    for idx, (_, content, original) in enumerate(examples):
        if idx in exempt:
            continue
        kinds = _process_state_kinds(content)
        if kinds and not kinds.issubset(restored.get(idx, set())):
            violations.append(original)
    return violations


def _docstring_violations(
    path: Path, checker: Callable[[str], list[str]] = hermeticity_violations
) -> list[str]:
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
        for line in checker(docstring):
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
        saved_cwd = os.getcwd()
        saved_path = list(sys.path)
        saved_trace = sys.gettrace()
        saved_profile = sys.getprofile()
        saved_recursion_limit = sys.getrecursionlimit()
        saved_max_digits = sys.get_int_max_str_digits()
        saved_switch_interval = sys.getswitchinterval()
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
            os.chdir(saved_cwd)
            sys.path[:] = saved_path
            sys.settrace(saved_trace)
            sys.setprofile(saved_profile)
            sys.setrecursionlimit(saved_recursion_limit)
            sys.set_int_max_str_digits(saved_max_digits)
            sys.setswitchinterval(saved_switch_interval)

        self.assertGreater(attempted, 0, "no doctest examples were executed")
        self.assertEqual(failures, [], "\n\n".join(failures))


class TestDoctestHermeticity(unittest.TestCase):
    """Doctest examples must not use shared/leaking temp locations, mutate
    ``os.environ`` without restoring it, or mutate process-global state
    without restoring it from a ``finally`` clause."""

    def test_flags_gettempdir_fixed_path(self) -> None:
        docstring = '>>> path = os.path.join(tempfile.gettempdir(), "x.txt")\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_literal_tmp_path(self) -> None:
        docstring = '>>> path = "/tmp/example_doctest.txt"\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_without_cleanup(self) -> None:
        docstring = ">>> tmpdir = tempfile.mkdtemp()\n"
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_with_success_path_rmtree_only(self) -> None:
        docstring = (
            ">>> tmpdir = tempfile.mkdtemp()\n"
            ">>> shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_argument_without_finally_cleanup(self) -> None:
        docstring = '>>> tmpdir = tempfile.mkdtemp(prefix="x_")\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_inside_try_without_finally_rmtree(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     pass\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_inside_try_with_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_after_try_finally_with_rmtree(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pass\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
            ">>> tmpdir = tempfile.mkdtemp()\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_removed_by_outer_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     try:\n"
            "...         tmpdir = tempfile.mkdtemp()\n"
            "...     finally:\n"
            "...         chdir(original)\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_temporary_directory(self) -> None:
        docstring = (
            ">>> with tempfile.TemporaryDirectory() as tmp:\n"
            '...     path = os.path.join(tmp, "x.txt")\n'
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_delete_false_without_finally_cleanup(self) -> None:
        docstring = (
            '>>> with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...     path = fh.name\n"
            ">>> os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_delete_false_with_spaces(self) -> None:
        docstring = '>>> tempfile.NamedTemporaryFile(delete = False)\n'
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_with_finally_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_without_finally_cleanup(self) -> None:
        docstring = ">>> fd, path = tempfile.mkstemp()\n>>> os.close(fd)\n"
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_delete_false_inside_try_without_finally_unlink(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     pass\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_delete_false_inside_try_with_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_inside_try_without_finally_close(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_inside_try_without_finally_unlink(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_restored_by_outer_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     try:\n"
            '...         with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...             path = fh.name\n"
            "...     finally:\n"
            "...         chdir(original)\n"
            "... finally:\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_finally_rmtree_of_other_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(other_dir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_of_aliased_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "...     alias = tmpdir\n"
            "... finally:\n"
            "...     shutil.rmtree(alias, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_delete_false_with_finally_unlink_of_other_path(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_with_finally_unlink_of_file_name(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         pass\n"
            "... finally:\n"
            "...     os.unlink(fh.name)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_delete_false_with_finally_unlink_method_of_path(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     path.unlink()\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_delete_false_with_finally_unlink_method_of_other(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     with tempfile.NamedTemporaryFile(delete=False) as fh:\n'
            "...         path = fh.name\n"
            "... finally:\n"
            "...     other_path.unlink()\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_finally_cleanup_of_other_variables(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(other_fd)\n"
            "...     os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_swapped_finally_cleanup_targets(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(path)\n"
            "...     os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_finally_cleanup_targets_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[1])\n"
            "...     os.unlink(pair[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_single_variable_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair)\n"
            "...     os.unlink(pair)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_walrus_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_walrus_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair[1])\n"
            "...     os.unlink(pair[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_walrus_single_variable_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair)\n"
            "...     os.unlink(pair)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd_var = pair[0]\n"
            "...     path_var = pair[1]\n"
            "... finally:\n"
            "...     os.close(fd_var)\n"
            "...     os.unlink(path_var)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_walrus_assignment(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_assignment_name(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(x[0])\n"
            "...     os.unlink(x[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_walrus_assignment_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair[1])\n"
            "...     os.unlink(pair[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_walrus_assignment_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(x)\n"
            "...     os.unlink(pair)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_attribute(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.pair[0])\n"
            "...     os.unlink(self.pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_single_variable_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.pair[1])\n"
            "...     os.unlink(self.pair[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_whole_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[0])\n"
            "...     os.unlink(alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_whole_alias_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[1])\n"
            "...     os.unlink(alias[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_later_unpacking(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_later_unpacking_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = pair\n"
            "... finally:\n"
            "...     os.close(path)\n"
            "...     os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_later_chained_unpacking_alias_subscripts(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[0])\n"
            "...     os.unlink(alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_later_chained_unpacking_alias_negatives(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[-2])\n"
            "...     os.unlink(alias[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_later_chained_unpacking_mixed(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_later_chained_unpacking_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[1])\n"
            "...     os.unlink(alias[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_later_chained_unpacking_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias)\n"
            "...     os.unlink(alias)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_later_chained_unpacking_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[0])\n"
            "...     os.unlink(alias[2])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_later_chained_starred_unpacking_alias_and_rest(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[0])\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_later_chained_starred_unpacking_fd_and_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = alias = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_later_chained_unpacking_alias_first_fd_path(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = fd, path = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_later_chained_unpacking_alias_first_subscripts(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = fd, path = pair\n"
            "... finally:\n"
            "...     os.close(alias[0])\n"
            "...     os.unlink(alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_bare_later_chained_unpacking_alias_first(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = fd, path = pair\n"
            "... finally:\n"
            "...     os.close(alias)\n"
            "...     os.unlink(alias)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_later_chained_unpacking_second_unpacking(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = x, y = pair\n"
            "... finally:\n"
            "...     os.close(x)\n"
            "...     os.unlink(y)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_later_chained_second_unpacking(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = x, y = pair\n"
            "... finally:\n"
            "...     os.close(y)\n"
            "...     os.unlink(x)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_later_chained_unpacking_two_whole_aliases(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = x = y = pair\n"
            "... finally:\n"
            "...     os.close(y[0])\n"
            "...     os.unlink(y[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_later_chained_unpacking_transitive_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = alias = pair\n"
            "...     alias2 = alias\n"
            "... finally:\n"
            "...     os.close(alias2[0])\n"
            "...     os.unlink(alias2[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_later_chained_unpacking_attribute_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, path = self.alias = pair\n"
            "... finally:\n"
            "...     os.close(self.alias[0])\n"
            "...     os.unlink(self.alias[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_spaced_subscript(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[ 0 ])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_compound(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(int(pair[0]))\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_chained_assignment_first(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(x[0])\n"
            "...     os.unlink(x[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_chained_assignment_second(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(y[0])\n"
            "...     os.unlink(y[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_chained_assignment(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(x[1])\n"
            "...     os.unlink(x[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_chained_assignment(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(x)\n"
            "...     os.unlink(y)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_three_way_chained(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     a = b = c = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(a[0])\n"
            "...     os.unlink(a[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_three_way_chained_last(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     a = b = c = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(c[0])\n"
            "...     os.unlink(c[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_tuple_then_chain_fd_path(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_tuple_then_chain_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(x[0])\n"
            "...     os.unlink(x[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_tuple_then_chain_y_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, path = x = y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(y[0])\n"
            "...     os.unlink(y[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_chained_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.x = self.y = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.x[0])\n"
            "...     os.unlink(self.x[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_chained_walrus(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (y := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(x[0])\n"
            "...     os.unlink(x[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_chained_walrus_name(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (y := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(y[0])\n"
            "...     os.unlink(y[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-2])\n"
            "...     os.unlink(pair[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_negative_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-1])\n"
            "...     os.unlink(pair[-2])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_mixed(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_zero(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_spaced_negative(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[ -2 ])\n"
            "...     os.unlink(pair[- 1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_compound(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(int(pair[-2]))\n"
            "...     os.unlink(pair[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd_var = pair[-2]\n"
            "...     path_var = pair[-1]\n"
            "... finally:\n"
            "...     os.close(fd_var)\n"
            "...     os.unlink(path_var)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_whole_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[-2])\n"
            "...     os.unlink(alias[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_walrus(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(pair[-2])\n"
            "...     os.unlink(pair[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_negative_attribute(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.pair[-2])\n"
            "...     os.unlink(self.pair[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_variable_subscript_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[i])\n"
            "...     os.unlink(pair[j])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_subscript_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[2])\n"
            "...     os.unlink(pair[-3])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_explicit_plus(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[+0])\n"
            "...     os.unlink(pair[+1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_zero_padded(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[00])\n"
            "...     os.unlink(pair[01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_padded_negative(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-02])\n"
            "...     os.unlink(pair[-01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_spaced_plus(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[ +0 ])\n"
            "...     os.unlink(pair[+ 1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_plus_compound(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(int(pair[+0]))\n"
            "...     os.unlink(pair[01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_plus_whole_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[+0])\n"
            "...     os.unlink(alias[01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_plus_variable_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd_var = pair[+0]\n"
            "...     path_var = pair[01]\n"
            "... finally:\n"
            "...     os.close(fd_var)\n"
            "...     os.unlink(path_var)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_plus_padded_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[01])\n"
            "...     os.unlink(pair[+0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_multi_digit_subscript_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[10])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_plus_out_of_range_subscript_single_variable(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[+2])\n"
            "...     os.unlink(pair[-03])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0_0])\n"
            "...     os.unlink(pair[0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_negative(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-0_2])\n"
            "...     os.unlink(pair[-0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_plus(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[+0_0])\n"
            "...     os.unlink(pair[+0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_spaced(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[ +0_0 ])\n"
            "...     os.unlink(pair[+ 0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_compound(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(int(pair[0_0]))\n"
            "...     os.unlink(pair[0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_alias(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd_var = pair[0_0]\n"
            "...     path_var = pair[0_1]\n"
            "... finally:\n"
            "...     os.close(fd_var)\n"
            "...     os.unlink(path_var)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_whole(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     alias = pair\n"
            "... finally:\n"
            "...     os.close(alias[0_0])\n"
            "...     os.unlink(alias[0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_single_variable_underscore_attr(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.pair[0_0])\n"
            "...     os.unlink(self.pair[0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_underscore_single_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0_1])\n"
            "...     os.unlink(pair[0_0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_multi_digit_underscore_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[1_0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_zero_two_underscore_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[0_2])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_negative_underscore_out_of_range(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[-0_3])\n"
            "...     os.unlink(pair[-0_1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_double_underscore_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0__0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_trailing_underscore_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(pair[0_])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_sole_starred_underscore(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[0_0])\n"
            "...     os.unlink(rest[0_1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_unpacking(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_negative(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_negative_zero(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[-0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_starred_unpacking_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_starred_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_negative_out_of_range_starred_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[-2])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_explicit_plus(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[+0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_zero_padded(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[00])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_padded_negative(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[-01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_starred_plus_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[+1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_starred_padded_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[01])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_starred_multi_digit_subscript(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[10])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_underscore_zero(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0_0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_starred_underscore_subscript(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0_1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_starred_underscore_multi_digit(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[1_0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_starred_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "...     path_var = rest[0]\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path_var)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_whole_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "...     rest_alias = rest\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest_alias[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_whole_alias_negative(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "...     rest_alias = rest\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest_alias[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_starred_whole_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "...     rest_alias = rest\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest_alias[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_spaced(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, * rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[ 0 ])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_parenthesized(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (fd, *rest) = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_list(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     [fd, *rest] = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *self.rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(self.rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_compound(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(str(rest[0]))\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_leading_starred(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_leading_starred_negative(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[-1])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_leading_starred_padded(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[+0])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_leading_starred_padded_subscript(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[01])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_swapped_leading_starred_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(path)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_out_of_range_leading_starred_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[1])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_sole_starred(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(rest[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_sole_starred_negative(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[-2])\n"
            "...     os.unlink(rest[-1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_sole_starred_padded(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[00])\n"
            "...     os.unlink(rest[+1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_sole_starred_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     *rest, = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(rest[1])\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_empty_middle(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     a, *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(a)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_cleanup_of_empty_starred_target(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     a, *rest, path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(a)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_later_starred_unpacking(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_later_starred_padded(
        self,
    ) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[00])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_later_starred_padded(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = pair\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[01])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_swapped_later_starred_unpacking(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     fd, *rest = pair\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_starred_then_chain(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = x = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_starred_walrus_pair(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fd, *rest = (pair := tempfile.mkstemp())\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_tuple_target(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, path in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_single_pair(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for pair in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(pair[0])\n"
            "...     os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_pair_padded(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for pair in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(pair[+0])\n"
            "...     os.unlink(pair[01])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_for_tuple_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, path in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(path)\n"
            "...     os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_with_bare_for_pair_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for pair in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(pair)\n"
            "...     os.unlink(pair)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_for_trailing_star(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, *rest in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_leading_star(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for *rest, path in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_sole_star(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for *rest, in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(rest[0])\n"
            "...     os.unlink(rest[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_out_of_range_for_star_subscript(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, *rest in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[1])\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_with_finally_cleanup_for_parenthesised(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for (fd, path) in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_list_target(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for [fd, path] in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_for_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for self.fd, self.path in [tempfile.mkstemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(self.fd)\n"
            "...     os.unlink(self.path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_of_for_target_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, path in [tempfile.mkstemp()]:\n"
            "...         alias = fd\n"
            "... finally:\n"
            "...     os.close(alias)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkdtemp_with_finally_rmtree_of_for_target(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for tmpdir in [tempfile.mkdtemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_finally_rmtree_of_other_for_target(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for tmpdir in [tempfile.mkdtemp()]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     shutil.rmtree(other_dir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_with_finally_unlink_of_for_file(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fh in [tempfile.NamedTemporaryFile(delete=False)]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.unlink(fh.name)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_later_for_unpacking(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     for fd, path in [pair]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_later_for_star(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     pair = tempfile.mkstemp()\n"
            "...     for fd, *rest in [pair]:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.close(fd)\n"
            "...     os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_for_target_without_finally_cleanup(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     pass\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkstemp_for_target_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(fd)\n"
            "...         os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkdtemp_for_target_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for tmpdir in [tempfile.mkdtemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_delete_false_for_target_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fh in [tempfile.NamedTemporaryFile(delete=False)]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.unlink(fh.name)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_single_pair_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for pair in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(pair[0])\n"
            "...         os.unlink(pair[1])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_for_star_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, *rest in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(fd)\n"
            "...         os.unlink(rest[0])\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_for_target_alias_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         alias = fd\n"
            "...     finally:\n"
            "...         os.close(alias)\n"
            "...         os.unlink(path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_for_target_finally_inside_loop_with_outer_try(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     for fd, path in [tempfile.mkstemp()]:\n"
            "...         try:\n"
            "...             pass\n"
            "...         finally:\n"
            "...             os.close(fd)\n"
            "...             os.unlink(path)\n"
            "... finally:\n"
            "...     pass\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_for_target_finally_inside_loop_other_var(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(other_fd)\n"
            "...         os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_for_target_swapped_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(path)\n"
            "...         os.unlink(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_for_target_partial_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_for_target_finally_inside_loop_other_var(self) -> None:
        docstring = (
            ">>> for tmpdir in [tempfile.mkdtemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         shutil.rmtree(other_dir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_for_target_finally_after_preceding_statement(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     do_something()\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(fd)\n"
            "...         os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_for_target_finally_conditionally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp()]:\n"
            "...     if True:\n"
            "...         try:\n"
            "...             pass\n"
            "...         finally:\n"
            "...             os.close(fd)\n"
            "...             os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkstemp_two_creations_for_target_finally_inside_loop(self) -> None:
        docstring = (
            ">>> for fd, path in [tempfile.mkstemp(), tempfile.mkstemp()]:\n"
            "...     try:\n"
            "...         pass\n"
            "...     finally:\n"
            "...         os.close(fd)\n"
            "...         os.unlink(path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_anonymous_mkdtemp_with_finally_rmtree(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(other_dir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_anonymous_delete_false_with_finally_unlink(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tempfile.NamedTemporaryFile(delete=False)\n"
            "... finally:\n"
            "...     os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_anonymous_mkstemp_with_finally_cleanup(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(other_fd)\n"
            "...     os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_delete_false_with_without_as_binding(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     with tempfile.NamedTemporaryFile(delete=False):\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.unlink(other_path)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_of_attribute_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(self.tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_finally_rmtree_of_other_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(other.tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_with_finally_rmtree_of_bare_name_for_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_of_attribute_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.tmpdir = tempfile.mkdtemp()\n"
            "...     alias = self.tmpdir\n"
            "... finally:\n"
            "...     shutil.rmtree(alias, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_finally_rmtree_of_alias_of_other_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "...     alias = self.tmpdir\n"
            "... finally:\n"
            "...     shutil.rmtree(alias, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_mkdtemp_with_finally_rmtree_of_dotted_other_for_plain(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     tmpdir = tempfile.mkdtemp()\n"
            "... finally:\n"
            "...     shutil.rmtree(other.tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_attribute_mkdtemp_without_finally_cleanup(self) -> None:
        docstring = ">>> self.tmpdir = tempfile.mkdtemp()\n"
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_with_finally_unlink_of_attribute_file_name(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.fh = tempfile.NamedTemporaryFile(delete=False)\n"
            "... finally:\n"
            "...     os.unlink(self.fh.name)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_delete_false_with_finally_unlink_of_other_attribute_name(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.fh = tempfile.NamedTemporaryFile(delete=False)\n"
            "... finally:\n"
            "...     os.unlink(other.fh.name)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_delete_false_with_finally_unlink_of_with_as_attribute(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     with tempfile.NamedTemporaryFile(delete=False) as self.fh:\n"
            "...         pass\n"
            "... finally:\n"
            "...     os.unlink(self.fh.name)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkstemp_with_finally_cleanup_of_attribute_targets(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.fd, self.path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.fd)\n"
            "...     os.unlink(self.path)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkstemp_with_swapped_attribute_cleanup_targets(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     self.fd, self.path = tempfile.mkstemp()\n"
            "... finally:\n"
            "...     os.close(self.path)\n"
            "...     os.unlink(self.fd)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_of_walrus_variable(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (tmpdir := tempfile.mkdtemp())\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_flags_mkdtemp_with_finally_rmtree_of_other_after_walrus(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (tmpdir := tempfile.mkdtemp())\n"
            "... finally:\n"
            "...     shutil.rmtree(other_dir, ignore_errors=True)\n"
        )
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_flags_walrus_mkdtemp_without_finally_cleanup(self) -> None:
        docstring = ">>> (tmpdir := tempfile.mkdtemp())\n"
        self.assertEqual(len(hermeticity_violations(docstring)), 1)

    def test_allows_mkdtemp_with_finally_rmtree_of_walrus_alias(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     (tmpdir := tempfile.mkdtemp())\n"
            "...     alias = tmpdir\n"
            "... finally:\n"
            "...     shutil.rmtree(alias, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkdtemp_with_finally_rmtree_of_walrus_in_assignment(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (tmpdir := tempfile.mkdtemp())\n"
            "... finally:\n"
            "...     shutil.rmtree(tmpdir, ignore_errors=True)\n"
        )
        self.assertEqual(hermeticity_violations(docstring), [])

    def test_allows_mkdtemp_with_finally_rmtree_of_assignment_name_of_walrus(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     x = (tmpdir := tempfile.mkdtemp())\n"
            "... finally:\n"
            "...     shutil.rmtree(x, ignore_errors=True)\n"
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

    def test_flags_environ_assignment_without_restore(self) -> None:
        docstring = '>>> os.environ["MY_VAR"] = "hello"\n'
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_flags_environ_pop_without_restore(self) -> None:
        docstring = '>>> os.environ.pop("MY_VAR", None)\n'
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_flags_mutating_helper_call_without_restore(self) -> None:
        docstring = '>>> set_env_var("MY_VAR", "hello")\n'
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_flags_environ_assignment_with_success_path_del_only(self) -> None:
        docstring = (
            '>>> os.environ["MY_VAR"] = "hello"\n'
            '>>> del os.environ["MY_VAR"]\n'
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 2)

    def test_flags_environ_assignment_with_success_path_unset_only(self) -> None:
        docstring = (
            '>>> os.environ["MY_VAR"] = "hello"\n'
            '>>> unset_env_var("MY_VAR")\n'
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 2)

    def test_allows_environ_assignment_restored_by_del_in_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     os.environ["MY_VAR"] = "hello"\n'
            "... finally:\n"
            '...     del os.environ["MY_VAR"]\n'
        )
        self.assertEqual(environ_mutation_violations(docstring), [])

    def test_allows_environ_assignment_restored_by_unset_in_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     os.environ["MY_VAR"] = "hello"\n'
            "... finally:\n"
            '...     unset_env_var("MY_VAR")\n'
        )
        self.assertEqual(environ_mutation_violations(docstring), [])

    def test_allows_environ_assignment_restored_by_outer_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     try:\n"
            '...         os.environ["MY_VAR"] = "hello"\n'
            "...     finally:\n"
            "...         pass\n"
            "... finally:\n"
            '...     del os.environ["MY_VAR"]\n'
        )
        self.assertEqual(environ_mutation_violations(docstring), [])

    def test_flags_environ_assignment_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     os.environ["MY_VAR"] = "hello"\n'
            "... finally:\n"
            '...     del os.environ["OTHER_VAR"]\n'
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_flags_environ_assignment_with_restore_inside_try_body(self) -> None:
        docstring = (
            ">>> try:\n"
            '...     os.environ["MY_VAR"] = "hello"\n'
            '...     del os.environ["MY_VAR"]\n'
            "... finally:\n"
            "...     pass\n"
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 2)

    def test_allows_patch_dict_environ(self) -> None:
        docstring = (
            ">>> with patch.dict(os.environ, {\"APP_DEBUG\": \"1\"}, clear=True):\n"
            '...     prefix_env("APP_")\n'
        )
        self.assertEqual(environ_mutation_violations(docstring), [])

    def test_allows_mutating_helper_inside_patch_dict(self) -> None:
        docstring = (
            ">>> with patch.dict(os.environ, {}, clear=True):\n"
            '...     set_env_var("MY_VAR", "hello")\n'
            '...     unset_env_var("MY_VAR")\n'
        )
        self.assertEqual(environ_mutation_violations(docstring), [])

    def test_flags_environ_assignment_after_patch_dict_block(self) -> None:
        docstring = (
            ">>> with patch.dict(os.environ, {}, clear=True):\n"
            "...     pass\n"
            '>>> os.environ["MY_VAR"] = "hello"\n'
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_flags_environ_assignment_before_patch_dict_block(self) -> None:
        docstring = (
            '>>> os.environ["MY_VAR"] = "hello"\n'
            ">>> with patch.dict(os.environ, {}, clear=True):\n"
            "...     pass\n"
        )
        self.assertEqual(len(environ_mutation_violations(docstring)), 1)

    def test_no_repository_doctest_mutates_environ_without_restore(self) -> None:
        findings: list[str] = []
        for path in sorted(REPOSITORY_ROOT.glob("*.py")):
            if path.name.startswith("_"):
                continue
            findings.extend(_docstring_violations(path, environ_mutation_violations))
        self.assertEqual(findings, [], "\n".join(findings))

    def test_flags_chdir_without_finally_restore(self) -> None:
        docstring = '>>> chdir(tmp)\n>>> chdir(original)\n'
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_fchdir_without_finally_restore(self) -> None:
        docstring = ">>> fchdir(fd)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_sys_path_insert_without_finally_restore(self) -> None:
        docstring = '>>> sys.path.insert(0, tmpdir)\n>>> sys.path.remove(tmpdir)\n'
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_setprofile_and_setrecursionlimit_without_finally(self) -> None:
        docstring = ">>> sys.setprofile(profiler)\n>>> sys.setrecursionlimit(200)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_settrace_without_finally_restore(self) -> None:
        docstring = (
            ">>> settrace(tracer)\n"
            ">>> set_int_max_str_digits(1000)\n"
            ">>> setswitchinterval(0.01)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 3)

    def test_allows_global_state_mutation_with_finally_restore(self) -> None:
        docstring = (
            ">>> previous = gettrace()\n"
            ">>> try:\n"
            "...     settrace(tracer)\n"
            "... finally:\n"
            "...     settrace(previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_flags_global_state_mutation_after_try_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     chdir(tmp)\n"
            "... finally:\n"
            "...     chdir(original)\n"
            ">>> chdir(leak)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_global_state_mutation_not_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     settrace(tracer)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(
            global_state_mutation_violations(docstring),
            ["...     settrace(tracer)"],
        )

    def test_allows_each_mutation_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     chdir(tmp)\n"
            "...     sys.path.insert(0, tmp)\n"
            "... finally:\n"
            "...     chdir(original)\n"
            "...     sys.path.remove(tmp)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_fchdir_restored_by_chdir_in_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     fchdir(fd)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_mutation_restored_by_outer_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     try:\n"
            "...         settrace(tracer)\n"
            "...     finally:\n"
            "...         chdir(original)\n"
            "... finally:\n"
            "...     settrace(previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_flags_umask_without_finally(self) -> None:
        docstring = ">>> os.umask(0o022)\n>>> os.umask(0o077)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_signal_signal_without_finally(self) -> None:
        docstring = ">>> signal.signal(signal.SIGINT, handler)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_locale_setlocale_without_finally(self) -> None:
        docstring = (
            ">>> locale.setlocale(locale.LC_ALL, 'C')\n"
            ">>> locale.setlocale(locale.LC_ALL, 'en_US')\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_threading_stack_size_without_finally(self) -> None:
        docstring = ">>> threading.stack_size(65536)\n>>> threading.stack_size(32768)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_flags_socket_setdefaulttimeout_without_finally(self) -> None:
        docstring = ">>> socket.setdefaulttimeout(30.0)\n>>> socket.setdefaulttimeout(10.0)\n"
        self.assertEqual(len(global_state_mutation_violations(docstring)), 2)

    def test_allows_umask_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     previous = os.umask(0o077)\n"
            "... finally:\n"
            "...     os.umask(previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_signal_signal_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     previous = signal.signal(signal.SIGINT, handler)\n"
            "... finally:\n"
            "...     signal.signal(signal.SIGINT, previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_locale_setlocale_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     previous = locale.setlocale(locale.LC_ALL, 'en_US')\n"
            "... finally:\n"
            "...     locale.setlocale(locale.LC_ALL, previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_threading_stack_size_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     previous = threading.stack_size(32768)\n"
            "... finally:\n"
            "...     threading.stack_size(previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_allows_socket_setdefaulttimeout_restored_by_matching_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     previous = socket.setdefaulttimeout(10.0)\n"
            "... finally:\n"
            "...     socket.setdefaulttimeout(previous)\n"
        )
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_flags_umask_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     os.umask(0o077)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_signal_signal_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     signal.signal(signal.SIGINT, handler)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_locale_setlocale_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     locale.setlocale(locale.LC_ALL, 'en_US')\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_threading_stack_size_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     threading.stack_size(32768)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_flags_socket_setdefaulttimeout_restored_by_unrelated_finally(self) -> None:
        docstring = (
            ">>> try:\n"
            "...     socket.setdefaulttimeout(10.0)\n"
            "... finally:\n"
            "...     chdir(original)\n"
        )
        self.assertEqual(len(global_state_mutation_violations(docstring)), 1)

    def test_ignores_prose_global_state_mentions(self) -> None:
        docstring = "This example calls chdir() and sys.path.insert() internally.\n"
        self.assertEqual(global_state_mutation_violations(docstring), [])

    def test_no_repository_doctest_mutates_global_state_without_finally(self) -> None:
        findings: list[str] = []
        for path in sorted(REPOSITORY_ROOT.glob("*.py")):
            if path.name.startswith("_"):
                continue
            findings.extend(
                _docstring_violations(path, global_state_mutation_violations)
            )
        self.assertEqual(findings, [], "\n".join(findings))


if __name__ == "__main__":
    unittest.main()
