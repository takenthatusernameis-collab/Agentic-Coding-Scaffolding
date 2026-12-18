"""Utilities for working with Python abstract syntax trees (wrapping :mod:`ast`).

>>> from ast_utils import parse, unparse, dump, literal_eval, find_all, walk
>>> import ast
>>> node = parse("x = 1 + 2")
>>> unparse(node).strip()
'x = 1 + 2'
>>> "Assign" in dump(node)
True
>>> literal_eval("[1, 2, 3]")
[1, 2, 3]
>>> names = [n.id for n in find_all(parse("x = y"), ast.Name)]
>>> sorted(names)
['x', 'y']
>>> any(isinstance(n, ast.BinOp) for n in walk(parse("a + b")))
True
"""

import ast as _ast

__all__ = [
    "copy_location",
    "dump",
    "find_all",
    "fix_missing_locations",
    "get_docstring",
    "get_source_segment",
    "increment_lineno",
    "iter_child_nodes",
    "iter_fields",
    "literal_eval",
    "node_to_string",
    "parse",
    "unparse",
    "walk",
]


def parse(source, filename="<unknown>", mode="exec"):
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    if not isinstance(filename, str):
        raise TypeError("filename must be a str")
    if mode not in ("exec", "eval", "single"):
        raise ValueError("mode must be one of 'exec', 'eval', 'single'")
    return _ast.parse(source, filename=filename, mode=mode)


def unparse(node):
    return _ast.unparse(node)


def dump(node, annotate_fields=True, include_attributes=False, indent=None):
    return _ast.dump(
        node,
        annotate_fields=annotate_fields,
        include_attributes=include_attributes,
        indent=indent,
    )


def literal_eval(node_or_string):
    return _ast.literal_eval(node_or_string)


def get_docstring(node, clean=True):
    return _ast.get_docstring(node, clean=clean)


def walk(node):
    return list(_ast.walk(node))


def iter_fields(node):
    return list(_ast.iter_fields(node))


def iter_child_nodes(node):
    return list(_ast.iter_child_nodes(node))


def find_all(node, node_type):
    result = [n for n in _ast.walk(node) if isinstance(n, node_type)]
    return result


def fix_missing_locations(node):
    return _ast.fix_missing_locations(node)


def increment_lineno(node, n=1):
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    return _ast.increment_lineno(node, n=n)


def copy_location(new_node, old_node):
    return _ast.copy_location(new_node, old_node)


def node_to_string(node):
    return _ast.unparse(node)


def get_source_segment(source: str, node: _ast.AST, *, padded: bool = False) -> str | None:
    """Return the source code segment for *node*, or ``None`` if unavailable.

    Thin validated wrapper around :func:`ast.get_source_segment`. Returns the
    exact text spanned by *node* (including its leading indentation when
    *padded* is true and the node sits inside an indented block), or ``None``
    when the node has no source location (for example a synthetic node built
    without position information) or the source cannot be resolved.

    Args:
        source: The source string the *node* was parsed from.
        node: An AST node carrying source location information.
        padded: If true, include the indentation of the enclosing line.

    Returns:
        The source segment as a string, or ``None`` when no segment can be
        determined.

    Raises:
        TypeError: If *source* is not a ``str``, *node* is not an
            :class:`ast.AST`, or *padded* is not a ``bool``.

    Examples:
        >>> import ast
        >>> source = "x = 1\\ny = 2\\n"
        >>> tree = ast.parse(source)
        >>> get_source_segment(source, tree.body[1])
        'y = 2'
        >>> get_source_segment(source, ast.Constant(value=1)) is None
        True
    """
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    if not isinstance(node, _ast.AST):
        raise TypeError("node must be an ast.AST")
    if not isinstance(padded, bool):
        raise TypeError("padded must be a bool")
    return _ast.get_source_segment(source, node, padded=padded)
