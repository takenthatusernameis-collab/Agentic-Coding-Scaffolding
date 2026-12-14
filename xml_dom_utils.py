"""XML DOM utilities wrapping stdlib xml.dom.minidom.

This module provides validated wrappers around the standard library
``xml.dom.minidom`` module for parsing, creating, and manipulating XML
documents using the DOM API. All functions validate their inputs and raise
``TypeError`` or ``ValueError`` on invalid arguments.
"""

from __future__ import annotations

import os
import xml.dom.minidom as minidom
from typing import Any, Optional, Union
from xml.dom.minicompat import NodeList
from xml.dom.minidom import (
    Document,
    DOMImplementation,
    Element,
    Node,
)
from xml.dom.minidom import (
    getDOMImplementation as _get_dom_implementation,
)
from xml.dom.minidom import (
    parse as _parse,
)
from xml.dom.minidom import (
    parseString as _parse_string,
)

__all__: list[str] = [
    "parse",
    "parse_string",
    "get_dom_implementation",
    "create_document",
    "create_element",
    "create_text_node",
    "create_comment",
    "create_cdata_section",
    "get_element_by_id",
    "get_elements_by_tag_name",
    "get_elements_by_tag_name_ns",
    "get_attribute",
    "set_attribute",
    "remove_attribute",
    "has_attribute",
    "node_to_string",
    "pretty_print",
    "normalize_document",
]


def parse(path: Union[str, os.PathLike[str]]) -> Document:
    """Parse an XML file and return a :class:`~xml.dom.minidom.Document`.

    Args:
        path: Path to the XML file.

    Returns:
        The parsed :class:`~xml.dom.minidom.Document`.

    Raises:
        TypeError: If ``path`` is not a string or path-like object.
        FileNotFoundError: If the file does not exist.  # audit-ignore: FileNotFoundError
        xml.parsers.expat.ExpatError: If the file is not well-formed XML.

    Examples:
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     path = os.path.join(tmp, "data.xml")
        ...     with open(path, "wb") as fh:
        ...         _ = fh.write(b"<root><child>text</child></root>")
        ...     doc = parse(path)
        ...     doc.documentElement.tagName
        'root'
    """
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path must be a string or path-like object")
    return _parse(os.fspath(path))


def parse_string(text: str) -> Document:
    """Parse an XML string and return a :class:`~xml.dom.minidom.Document`.

    Args:
        text: The XML document as a string.

    Returns:
        The parsed :class:`~xml.dom.minidom.Document`.

    Raises:
        TypeError: If ``text`` is not a string.
        xml.parsers.expat.ExpatError: If ``text`` is not well-formed XML.

    Examples:
        >>> doc = parse_string('<root><child>text</child></root>')
        >>> doc.documentElement.tagName
        'root'
        >>> doc.documentElement.firstChild.tagName
        'child'
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return _parse_string(text)


def get_dom_implementation() -> DOMImplementation:
    """Return the default :class:`~xml.dom.minidom.DOMImplementation`.

    Returns:
        A :class:`~xml.dom.minidom.DOMImplementation` instance.

    Examples:
        >>> impl = get_dom_implementation()
        >>> impl.hasFeature("XML", "1.0")
        True
    """
    return _get_dom_implementation()


def create_document(
    namespace_uri: Optional[str] = None,
    qualified_name: Optional[str] = None,
    doctype: Any = None,
) -> Document:
    """Create a new empty :class:`~xml.dom.minidom.Document`.

    Args:
        namespace_uri: The namespace URI of the document element.
        qualified_name: The qualified name of the document element.
        doctype: Optional DocumentType to associate with the document.

    Returns:
        A new :class:`~xml.dom.minidom.Document`.

    Raises:
        TypeError: If arguments are not of expected types.

    Examples:
        >>> doc = create_document()
        >>> isinstance(doc, Document)
        True
        >>> doc = create_document(None, "root")
        >>> doc.documentElement.tagName
        'root'
    """
    if namespace_uri is not None and not isinstance(namespace_uri, str):
        raise TypeError("namespace_uri must be a string or None")
    if qualified_name is not None and not isinstance(qualified_name, str):
        raise TypeError("qualified_name must be a string or None")
    impl = get_dom_implementation()
    return impl.createDocument(namespace_uri, qualified_name, doctype)


def create_element(document: Document, tag_name: str) -> Element:
    """Create a new :class:`~xml.dom.minidom.Element` in the given document.

    Args:
        document: The owner document.
        tag_name: The tag name of the element.

    Returns:
        A new :class:`~xml.dom.minidom.Element`.

    Raises:
        TypeError: If ``document`` is not a Document or ``tag_name`` is not a string.

    Examples:
        >>> doc = create_document()
        >>> elem = create_element(doc, "child")
        >>> elem.tagName
        'child'
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    if not isinstance(tag_name, str):
        raise TypeError("tag_name must be a string")
    return document.createElement(tag_name)


def create_text_node(document: Document, data: str) -> minidom.Text:
    """Create a new :class:`~xml.dom.minidom.Text` node in the given document.

    Args:
        document: The owner document.
        data: The text content.

    Returns:
        A new :class:`~xml.dom.minidom.Text` node.

    Raises:
        TypeError: If ``document`` is not a Document or ``data`` is not a string.

    Examples:
        >>> doc = create_document()
        >>> text = create_text_node(doc, "hello")
        >>> text.data
        'hello'
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    return document.createTextNode(data)


def create_comment(document: Document, data: str) -> minidom.Comment:
    """Create a new :class:`~xml.dom.minidom.Comment` node in the given document.

    Args:
        document: The owner document.
        data: The comment content.

    Returns:
        A new :class:`~xml.dom.minidom.Comment` node.

    Raises:
        TypeError: If ``document`` is not a Document or ``data`` is not a string.

    Examples:
        >>> doc = create_document()
        >>> comment = create_comment(doc, " a comment ")
        >>> comment.data
        ' a comment '
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    return document.createComment(data)


def create_cdata_section(document: Document, data: str) -> minidom.CDATASection:
    """Create a new :class:`~xml.dom.minidom.CDATASection` node in the given document.

    Args:
        document: The owner document.
        data: The CDATA content.

    Returns:
        A new :class:`~xml.dom.minidom.CDATASection` node.

    Raises:
        TypeError: If ``document`` is not a Document or ``data`` is not a string.

    Examples:
        >>> doc = create_document()
        >>> cdata = create_cdata_section(doc, "<unescaped>")
        >>> cdata.data
        '<unescaped>'
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    return document.createCDATASection(data)


def get_element_by_id(document: Document, element_id: str) -> Optional[Element]:
    """Return the element with the given ID, or ``None`` if not found.

    Args:
        document: The document to search.
        element_id: The ID attribute value to find.

    Returns:
        The matching :class:`~xml.dom.minidom.Element` or ``None``.

    Raises:
        TypeError: If ``document`` is not a Document or ``element_id`` is not a string.
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    if not isinstance(element_id, str):
        raise TypeError("element_id must be a string")
    return _find_by_id(document, element_id)


def _find_by_id(node: Node, element_id: str) -> Optional[Element]:
    if node.nodeType == Node.ELEMENT_NODE and isinstance(node, Element):
        if node.getAttribute("id") == element_id:
            return node
    for child in node.childNodes:
        found = _find_by_id(child, element_id)
        if found is not None:
            return found
    return None


def get_elements_by_tag_name(element: Element, tag_name: str) -> NodeList:
    """Return a :class:`~xml.dom.minidom.NodeList` of all elements with the given tag name.

    Args:
        element: The element to search within (typically the document element).
        tag_name: The tag name to match, or "*" for all tags.

    Returns:
        A :class:`~xml.dom.minidom.NodeList` of matching elements.

    Raises:
        TypeError: If ``element`` is not an Element or ``tag_name`` is not a string.

    Examples:
        >>> doc = parse_string('<root><child/><child/></root>')
        >>> children = get_elements_by_tag_name(doc.documentElement, "child")
        >>> len(children)
        2
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(tag_name, str):
        raise TypeError("tag_name must be a string")
    return element.getElementsByTagName(tag_name)


def get_elements_by_tag_name_ns(
    element: Element, namespace_uri: str, local_name: str
) -> NodeList:
    """Return a :class:`~xml.dom.minidom.NodeList` of elements by namespace and local name.

    Args:
        element: The element to search within.
        namespace_uri: The namespace URI.
        local_name: The local name of the element.

    Returns:
        A :class:`~xml.dom.minidom.NodeList` of matching elements.

    Raises:
        TypeError: If arguments are not of expected types.
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(namespace_uri, str):
        raise TypeError("namespace_uri must be a string")
    if not isinstance(local_name, str):
        raise TypeError("local_name must be a string")
    matches = list(element.getElementsByTagNameNS(namespace_uri, local_name))
    if (
        element.namespaceURI == namespace_uri
        and element.localName == local_name
    ):
        matches.insert(0, element)
    return NodeList(matches)


def get_attribute(element: Element, name: str, default: Optional[str] = None) -> Optional[str]:
    """Return the value of attribute ``name`` on ``element``, or ``default``.

    Args:
        element: The target element.
        name: The attribute name.
        default: Value returned when the attribute is absent.

    Returns:
        The attribute value, or ``default`` if the attribute is not present.

    Raises:
        TypeError: If ``element`` is not an Element, or ``name``/``default``
            have invalid types.

    Examples:
        >>> doc = parse_string('<root id="main"/>')
        >>> get_attribute(doc.documentElement, "id")
        'main'
        >>> get_attribute(doc.documentElement, "missing") is None
        True
        >>> get_attribute(doc.documentElement, "missing", default="n/a")
        'n/a'
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if default is not None and not isinstance(default, str):
        raise TypeError("default must be a string or None")
    if element.hasAttribute(name):
        return element.getAttribute(name)
    return default


def set_attribute(element: Element, name: str, value: str) -> None:
    """Set the attribute ``name`` on ``element`` to ``value``.

    Args:
        element: The target element.
        name: The attribute name.
        value: The attribute value.

    Raises:
        TypeError: If ``element`` is not an Element, or ``name``/``value``
            are not strings.

    Examples:
        >>> doc = create_document()
        >>> elem = create_element(doc, "node")
        >>> set_attribute(elem, "key", "value")
        >>> elem.getAttribute("key")
        'value'
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(name, str) or not isinstance(value, str):
        raise TypeError("name and value must be strings")
    element.setAttribute(name, value)


def remove_attribute(element: Element, name: str) -> None:
    """Remove the attribute ``name`` from ``element``.

    Args:
        element: The target element.
        name: The attribute name to remove.

    Raises:
        TypeError: If ``element`` is not an Element or ``name`` is not a string.
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    element.removeAttribute(name)


def has_attribute(element: Element, name: str) -> bool:
    """Return ``True`` if ``element`` has an attribute ``name``.

    Args:
        element: The target element.
        name: The attribute name to check.

    Returns:
        ``True`` if the attribute exists, ``False`` otherwise.

    Raises:
        TypeError: If ``element`` is not an Element or ``name`` is not a string.

    Examples:
        >>> doc = parse_string('<root id="main"/>')
        >>> has_attribute(doc.documentElement, "id")
        True
        >>> has_attribute(doc.documentElement, "class")
        False
    """
    if not isinstance(element, Element):
        raise TypeError("element must be an Element")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    return element.hasAttribute(name)


def node_to_string(node: Node, encoding: Optional[str] = None) -> Union[str, bytes]:
    """Serialize ``node`` to an XML string or bytes.

    Args:
        node: The node to serialize.
        encoding: Optional encoding name (e.g., "utf-8"). If ``None``, returns
            a string; otherwise returns bytes.

    Returns:
        The serialized XML as string or bytes.

    Raises:
        TypeError: If ``node`` is not a Node or ``encoding`` is not a string or None.
    """
    if not isinstance(node, Node):
        raise TypeError("node must be a Node")
    if encoding is not None and not isinstance(encoding, str):
        raise TypeError("encoding must be a string or None")
    if encoding is None:
        return node.toxml()
    return node.toxml(encoding)


def pretty_print(
    node: Node,
    indent: str = "  ",
    newl: str = "\n",
    encoding: Optional[str] = None,
) -> Union[str, bytes]:
    """Serialize ``node`` to a pretty-printed XML string or bytes.

    Args:
        node: The node to serialize.
        indent: Indentation string (default: two spaces).
        newl: Newline string (default: "\\n").
        encoding: Optional encoding name (e.g., "utf-8"). If ``None``, returns
            a string; otherwise returns bytes.

    Returns:
        The pretty-printed XML as string or bytes.

    Raises:
        TypeError: If ``node`` is not a Node, ``indent``/``newl``/``encoding``
            have invalid types.
    """
    if not isinstance(node, Node):
        raise TypeError("node must be a Node")
    if not isinstance(indent, str):
        raise TypeError("indent must be a string")
    if not isinstance(newl, str):
        raise TypeError("newl must be a string")
    if encoding is not None and not isinstance(encoding, str):
        raise TypeError("encoding must be a string or None")
    if encoding is None:
        return node.toprettyxml(indent=indent, newl=newl)
    return node.toprettyxml(indent=indent, newl=newl, encoding=encoding)


def normalize_document(document: Document) -> None:
    """Normalize the document (merge adjacent text nodes, remove empty ones).

    Args:
        document: The document to normalize.

    Raises:
        TypeError: If ``document`` is not a Document.

    Examples:
        >>> doc = parse_string('<root><child>hello</child> world</root>')
        >>> normalize_document(doc)
        >>> len(doc.documentElement.childNodes)
        2
    """
    if not isinstance(document, Document):
        raise TypeError("document must be a Document")
    document.normalize()


if __name__ == "__main__":
    import doctest

    doctest.testmod()
