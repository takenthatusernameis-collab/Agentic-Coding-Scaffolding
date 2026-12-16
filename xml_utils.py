"""XML parsing and generation utilities.

Provides helpers for parsing XML documents and strings, building XML elements,
converting between elements and dictionaries, querying with XPath, and
serializing elements back to strings using the standard library
``xml.etree.ElementTree`` module. All functions validate their inputs and raise
``TypeError`` or ``ValueError`` on invalid arguments.
"""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from typing import IO, Any, Iterator, Literal, Optional, Union

__all__: list[str] = [
    "parse_xml",
    "parse_xml_string",
    "iterparse",
    "build_xml",
    "add_child",
    "create_sub_element",
    "set_attribute",
    "get_attribute",
    "element_to_dict",
    "dict_to_element",
    "find_elements",
    "find_element",
    "indent",
    "canonicalize",
    "get_element_text",
    "set_element_text",
    "xml_to_string",
    "tostringlist",
    "validate_well_formed",
]

_VALID_ITERPARSE_EVENTS = frozenset(
    {"start", "end", "comment", "pi", "start-ns", "end-ns"}
)
IterparseEvent = Literal["start", "end", "comment", "pi", "start-ns", "end-ns"]


def parse_xml(path: Union[str, os.PathLike[str]]) -> ET.ElementTree[ET.Element]:
    """Parse an XML file and return its :class:`~xml.etree.ElementTree.ElementTree`.

    Args:
        path: Path to the XML file.

    Returns:
        The parsed :class:`~xml.etree.ElementTree.ElementTree`.

    Raises:
        TypeError: If ``path`` is not a string or path-like object.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        xml.etree.ElementTree.ParseError: If the file is not well-formed XML.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data.xml")
        ...     with open(path, "wb") as fh:
        ...         _ = fh.write(b"<root><child>text</child></root>")
        ...     tree = parse_xml(path)
        ...     tree.getroot().tag
        'root'
    """
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path must be a string or path-like object")
    return ET.parse(os.fspath(path))


def parse_xml_string(text: str) -> ET.Element:
    """Parse an XML string and return its root :class:`~xml.etree.ElementTree.Element`.

    Args:
        text: The XML document as a string.

    Returns:
        The root :class:`~xml.etree.ElementTree.Element`.

    Raises:
        TypeError: If ``text`` is not a string.
        xml.etree.ElementTree.ParseError: If ``text`` is not well-formed XML.

    Examples:
        >>> parse_xml_string('<root><child a="1">text</child></root>').tag
        'root'
        >>> parse_xml_string('<root><child a="1">text</child></root>').find("child").text
        'text'
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return ET.fromstring(text)


def iterparse(
    source: Union[str, os.PathLike[str], IO[Any]],
    events: Optional[list[IterparseEvent]] = None,
) -> Iterator[tuple[str, ET.Element]]:
    """Incrementally parse XML from *source*, yielding ``(event, element)`` pairs.

    A thin, validated wrapper around :func:`xml.etree.ElementTree.iterparse`
    that streams parse events instead of building the whole tree up front. The
    *source* may be a file path, a path-like object, or an open file-like
    object. *events* selects which events to emit; when ``None`` the standard
    library default (``("end",)``) is used.

    Args:
        source: A file path, path-like object, or open file-like object to read.
        events: An optional sequence of event names drawn from ``"start"``,
            ``"end"``, ``"start-ns"``, and ``"end-ns"``. ``None`` uses the
            standard library default.

    Returns:
        An iterator of ``(event, element)`` tuples.

    Raises:
        TypeError: If *source* is not a string, path-like, or file-like object,
            or *events* is neither ``None`` nor a sequence of strings.
        ValueError: If *events* contains an unknown event name.
        xml.etree.ElementTree.ParseError: If the source is not well-formed XML.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data.xml")
        ...     with open(path, "wb") as fh:
        ...         _ = fh.write(b"<root><child>text</child></root>")
        ...     first = [(event, elem.tag) for event, elem in iterparse(path)]
        ...     pairs = [
        ...         (event, elem.tag)
        ...         for event, elem in iterparse(path, events=("start", "end"))
        ...     ]
        >>> first
        [('end', 'child'), ('end', 'root')]
        >>> pairs
        [('start', 'root'), ('start', 'child'), ('end', 'child'), ('end', 'root')]
    """
    if not isinstance(source, (str, os.PathLike)) and not hasattr(source, "read"):
        raise TypeError("source must be a string, path-like, or file-like object")
    if events is not None:
        if isinstance(events, str) or not isinstance(events, (list, tuple)):
            raise TypeError("events must be a sequence of strings or None")
        for event in events:
            if not isinstance(event, str):
                raise TypeError("each event must be a string")
            if event not in _VALID_ITERPARSE_EVENTS:
                raise ValueError(f"Unknown iterparse event: {event!r}")
    if events is None:
        return ET.iterparse(source)
    return ET.iterparse(source, events=events)


def build_xml(tag: str, text: Optional[str] = None, **attributes: str) -> ET.Element:
    """Build an XML element with the given tag, optional text, and attributes.

    Args:
        tag: The element tag name.
        text: Optional text content of the element.
        attributes: Element attributes as keyword arguments.

    Returns:
        A new :class:`~xml.etree.ElementTree.Element`.

    Raises:
        TypeError: If ``tag`` or ``text`` is not a string, or if any attribute
            name or value is not a string.

    Examples:
        >>> root = build_xml("root", attr="value")
        >>> root.tag
        'root'
        >>> root.get("attr")
        'value'
    """
    if not isinstance(tag, str):
        raise TypeError("tag must be a string")
    if text is not None and not isinstance(text, str):
        raise TypeError("text must be a string or None")
    for key, value in attributes.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("attribute names and values must be strings")
    element = ET.Element(tag)
    if text is not None:
        element.text = text
    for key, value in attributes.items():
        element.set(key, value)
    return element


def add_child(parent: ET.Element, child: ET.Element) -> None:
    """Append ``child`` as a sub-element of ``parent``.

    Args:
        parent: The parent element.
        child: The child element to append.

    Raises:
        TypeError: If either argument is not an :class:`~xml.etree.ElementTree.Element`.
    """
    if not isinstance(parent, ET.Element):
        raise TypeError("parent must be an Element")
    if not isinstance(child, ET.Element):
        raise TypeError("child must be an Element")
    parent.append(child)


def create_sub_element(
    parent: ET.Element,
    tag: str,
    text: Optional[str] = None,
    **attributes: str,
) -> ET.Element:
    """Create and append a sub-element to ``parent``.

    A thin, validated wrapper around :func:`xml.etree.ElementTree.SubElement`
    that creates a new element with *tag*, optional *text*, and *attributes*,
    appends it to *parent*, and returns the new element.

    Args:
        parent: The element to append the new sub-element to.
        tag: The sub-element's tag name.
        text: Optional text content of the sub-element.
        attributes: Sub-element attributes as keyword arguments.

    Returns:
        The newly created :class:`~xml.etree.ElementTree.Element`.

    Raises:
        TypeError: If ``parent`` is not an Element, ``tag`` or ``text`` is not
            a string, or any attribute name or value is not a string.

    Examples:
        >>> root = build_xml("root")
        >>> child = create_sub_element(root, "child", text="hello", attr="value")
        >>> child.tag
        'child'
        >>> child.text
        'hello'
        >>> child.get("attr")
        'value'
        >>> len(root)
        1
        >>> root[0] is child
        True
    """
    if not isinstance(parent, ET.Element):
        raise TypeError("parent must be an Element")
    if not isinstance(tag, str):
        raise TypeError("tag must be a string")
    if text is not None and not isinstance(text, str):
        raise TypeError("text must be a string or None")
    for key, value in attributes.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("attribute names and values must be strings")
    element = ET.SubElement(parent, tag, attrib=attributes)
    if text is not None:
        element.text = text
    return element


def set_attribute(element: ET.Element, key: str, value: str) -> None:
    """Set the attribute ``key`` on ``element`` to ``value``.

    Args:
        element: The target element.
        key: The attribute name.
        value: The attribute value.

    Raises:
        TypeError: If ``element`` is not an Element, or ``key``/``value`` are
            not strings.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(key, str) or not isinstance(value, str):
        raise TypeError("key and value must be strings")
    element.set(key, value)


def get_attribute(element: ET.Element, key: str, default: Optional[str] = None) -> Optional[str]:
    """Return the value of attribute ``key`` on ``element``, or ``default``.

    Args:
        element: The target element.
        key: The attribute name.
        default: Value returned when the attribute is absent.

    Returns:
        The attribute value, or ``default`` if the attribute is not present.

    Raises:
        TypeError: If ``element`` is not an Element, or ``key``/``default``
            have invalid types.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(key, str):
        raise TypeError("key must be a string")
    if default is not None and not isinstance(default, str):
        raise TypeError("default must be a string or None")
    return element.get(key, default)


def element_to_dict(element: ET.Element) -> dict[str, Any]:
    """Convert ``element`` and its descendants into a nested dictionary.

    The dictionary has keys ``tag``, ``attributes``, ``text``, and ``children``,
    where ``children`` is a list of dictionaries produced recursively.

    Args:
        element: The element to convert.

    Returns:
        A nested dictionary representation of ``element``.

    Raises:
        TypeError: If ``element`` is not an :class:`~xml.etree.ElementTree.Element`.

    Examples:
        >>> tree = parse_xml_string('<root><child a="1">text</child></root>')
        >>> d = element_to_dict(tree)
        >>> d["tag"]
        'root'
        >>> d["children"][0]["tag"]
        'child'
        >>> d["children"][0]["attributes"]
        {'a': '1'}
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    return {
        "tag": element.tag,
        "attributes": dict(element.attrib),
        "text": element.text,
        "children": [element_to_dict(child) for child in element],
    }


def dict_to_element(tag: str, data: dict[str, Any]) -> ET.Element:
    """Build an :class:`~xml.etree.ElementTree.Element` from a nested dictionary.

    The dictionary may contain ``attributes`` (dict), ``text`` (str), and
    ``children`` (list of dicts) keys, matching the output of
    :func:`element_to_dict`.

    Args:
        tag: The element tag name.
        data: A nested dictionary describing the element.

    Returns:
        A new :class:`~xml.etree.ElementTree.Element`.

    Raises:
        TypeError: If ``tag`` is not a string or ``data`` has an invalid shape.
    """
    if not isinstance(tag, str):
        raise TypeError("tag must be a string")
    if not isinstance(data, dict):
        raise TypeError("data must be a dictionary")
    element = ET.Element(tag)
    attributes = data.get("attributes", {})
    if not isinstance(attributes, dict):
        raise TypeError("data['attributes'] must be a dictionary")
    for key, value in attributes.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("attribute names and values must be strings")
        element.set(key, value)
    text = data.get("text")
    if text is not None:
        if not isinstance(text, str):
            raise TypeError("data['text'] must be a string or None")
        element.text = text
    children = data.get("children", [])
    if not isinstance(children, list):
        raise TypeError("data['children'] must be a list")
    for child in children:
        if not isinstance(child, dict):
            raise TypeError("each child must be a dictionary")
        child_tag = child.get("tag")
        if not isinstance(child_tag, str):
            raise TypeError("each child must have a string 'tag'")
        child_element = dict_to_element(child_tag, child)
        element.append(child_element)
    return element


def find_elements(element: ET.Element, xpath: str) -> list[ET.Element]:
    """Return all elements matching ``xpath`` relative to ``element``.

    Args:
        element: The element to search within.
        xpath: An XPath expression.

    Returns:
        A list of matching :class:`~xml.etree.ElementTree.Element` objects.

    Raises:
        TypeError: If ``element`` is not an Element or ``xpath`` is not a string.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(xpath, str):
        raise TypeError("xpath must be a string")
    return element.findall(xpath)


def find_element(element: ET.Element, xpath: str) -> Optional[ET.Element]:
    """Return the first element matching ``xpath`` relative to ``element``.

    Args:
        element: The element to search within.
        xpath: An XPath expression.

    Returns:
        The first matching element, or ``None`` if no match is found.

    Raises:
        TypeError: If ``element`` is not an Element or ``xpath`` is not a string.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(xpath, str):
        raise TypeError("xpath must be a string")
    return element.find(xpath)


def get_element_text(
    element: ET.Element, xpath: str, default: Optional[str] = None
) -> Optional[str]:
    """Return the text content of the first element matching ``xpath``.

    Args:
        element: The element to search within.
        xpath: An XPath expression locating the target element.
        default: Value returned when no matching element is found.

    Returns:
        The text content of the matched element, or ``default``.

    Raises:
        TypeError: If ``element`` is not an Element, ``xpath`` is not a string,
            or ``default`` is not a string or None.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(xpath, str):
        raise TypeError("xpath must be a string")
    if default is not None and not isinstance(default, str):
        raise TypeError("default must be a string or None")
    found = element.find(xpath)
    if found is None:
        return default
    return found.text


def set_element_text(element: ET.Element, text: str) -> None:
    """Set the text content of ``element`` to ``text``.

    Args:
        element: The target element.
        text: The text content to set.

    Raises:
        TypeError: If ``element`` is not an Element or ``text`` is not a string.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    element.text = text


def xml_to_string(element: ET.Element, xml_declaration: bool = True) -> str:
    """Serialize ``element`` and its descendants to an XML string.

    Args:
        element: The element to serialize.
        xml_declaration: Whether to include an XML declaration.

    Returns:
        The XML document as a string.

    Raises:
        TypeError: If ``element`` is not an Element or ``xml_declaration``
            is not a bool.
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(xml_declaration, bool):
        raise TypeError("xml_declaration must be a bool")
    return ET.tostring(element, encoding="unicode", xml_declaration=xml_declaration)


def tostringlist(element: ET.Element, encoding: Optional[str] = None) -> list[Any]:
    """Serialize ``element`` to a list of string (or bytes) chunks.

    A thin, validated wrapper around
    :func:`xml.etree.ElementTree.tostringlist`. The chunks join back into the
    full serialization, which is convenient for streaming an element out in
    pieces. With ``encoding="unicode"`` the chunks are :class:`str`; otherwise
    they are :class:`bytes`.

    Args:
        element: The element to serialize.
        encoding: The output encoding. ``"unicode"`` yields ``str`` chunks; any
            other value (or ``None``) yields ``bytes`` chunks.

    Returns:
        A list of serialized chunks that concatenate to the full document.

    Raises:
        TypeError: If ``element`` is not an Element, or ``encoding`` is neither
            a string nor ``None``.

    Examples:
        >>> element = build_xml("empty")
        >>> "".join(tostringlist(element, encoding="unicode"))
        '<empty />'
        >>> parent = build_xml("parent")
        >>> _ = add_child(parent, build_xml("child", text="hi"))
        >>> "".join(tostringlist(parent, encoding="unicode"))
        '<parent><child>hi</child></parent>'
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if encoding is not None and not isinstance(encoding, str):
        raise TypeError("encoding must be a string or None")
    return ET.tostringlist(element, encoding=encoding)


def indent(element: ET.Element, space: str = "  ") -> None:
    """Indent ``element`` and its descendants in place for pretty printing.

    A thin, validated wrapper around :func:`xml.etree.ElementTree.indent`
    (Python 3.9+). It rewrites the element tree's ``text`` and ``tail``
    attributes so that serializing the element produces a pretty-printed
    document. The tree is modified in place and the function returns ``None``.

    Args:
        element: The element to indent.
        space: The indentation string used for each level. Defaults to two
            spaces.

    Returns:
        ``None``. The element tree is modified in place.

    Raises:
        TypeError: If ``element`` is not an Element, or ``space`` is not a
            string.

    Examples:
        >>> element = build_xml("root")
        >>> _ = add_child(element, build_xml("child", text="hi"))
        >>> indent(element)
        >>> xml_to_string(element, xml_declaration=False)
        '<root>\\n  <child>hi</child>\\n</root>'
        >>> indent(element, space="\\t")
        >>> xml_to_string(element, xml_declaration=False)
        '<root>\\n\\t<child>hi</child>\\n</root>'
    """
    if not isinstance(element, ET.Element):
        raise TypeError("element must be an Element")
    if not isinstance(space, str):
        raise TypeError("space must be a string")
    ET.indent(element, space=space)


def canonicalize(
    xml_data: str,
    *,
    with_comments: bool = False,
    strip_text: bool = False,
) -> str:
    """Return the C14N 2.0 canonical form of an XML document string.

    A thin, validated wrapper around :func:`xml.etree.ElementTree.canonicalize`
    (Python 3.8+). Canonical XML (C14N) is a normalized serialization used for
    byte-for-byte comparison and digital signatures; equivalent documents that
    differ only in insignificant ways (attribute order, quoting, empty-element
    style) canonicalize to the same string.

    Args:
        xml_data: The XML document to canonicalize.
        with_comments: Keep comments in the output. Defaults to ``False``.
        strip_text: Discard whitespace-only text nodes. Defaults to ``False``.

    Returns:
        The canonicalized XML document as a string.

    Raises:
        TypeError: If ``xml_data`` is not a string, or ``with_comments`` /
            ``strip_text`` is not a bool.
        xml.etree.ElementTree.ParseError: If ``xml_data`` is not well-formed
            XML.

    Examples:
        >>> canonicalize("<root><child>hi</child></root>")
        '<root><child>hi</child></root>'
        >>> canonicalize("<root><!--c--><child/></root>", with_comments=True)
        '<root><!--c--><child></child></root>'
        >>> canonicalize("<root>  <child/>  </root>", strip_text=True)
        '<root><child></child></root>'
    """
    if not isinstance(xml_data, str):
        raise TypeError("xml_data must be a string")
    if not isinstance(with_comments, bool):
        raise TypeError("with_comments must be a bool")
    if not isinstance(strip_text, bool):
        raise TypeError("strip_text must be a bool")
    return ET.canonicalize(
        xml_data,
        with_comments=with_comments,
        strip_text=strip_text,
    )


def validate_well_formed(text: str) -> bool:
    """Return ``True`` if ``text`` is well-formed XML, otherwise ``False``.

    Args:
        text: The candidate XML document as a string.

    Returns:
        ``True`` if ``text`` parses as well-formed XML, otherwise ``False``.

    Raises:
        TypeError: If ``text`` is not a string.

    Examples:
        >>> validate_well_formed("<root/>")
        True
        >>> validate_well_formed("<root>")
        False
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    try:
        ET.fromstring(text)
    except ET.ParseError:
        return False
    return True


if __name__ == "__main__":
    import doctest

    doctest.testmod()
