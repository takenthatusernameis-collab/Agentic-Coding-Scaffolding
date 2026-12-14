"""SAX event-driven XML parsing utilities wrapping stdlib :mod:`xml.sax`.

:mod:`xml.sax` provides the SAX (Simple API for XML) event-driven parser: the
:class:`~xml.sax.handler.ContentHandler` callback interface, the
:func:`~xml.sax.parse` / :func:`~xml.sax.parseString` entry points, the
:class:`~xml.sax.xmlreader.InputSource` input object, and the
:class:`~xml.sax.SAXException` family of parse errors. This module re-exports
those objects and adds validated helpers so mistakes fail fast with a clear
:class:`TypeError` or :class:`ValueError` before the standard library is reached.

The SAX parser is event-driven: a :class:`ContentHandler` receives
``startElement``/``endElement``/``characters`` callbacks as the document is
streamed, so it suits large documents that do not fit in memory as a DOM.
"""

from __future__ import annotations

import os
from xml.sax import (
    InputSource,
    SAXException,
    SAXParseException,
    make_parser,
)
from xml.sax.handler import ContentHandler, ErrorHandler
from xml.sax.xmlreader import AttributesImpl

__all__ = [
    "ContentHandler",
    "ErrorHandler",
    "InputSource",
    "SAXException",
    "SAXParseException",
    "make_parser",
    "create_input_source",
    "parse_xml_sax",
    "parse_xml_string",
]


class _RecordingHandler(ContentHandler):
    """A :class:`ContentHandler` that records SAX events (used by doctests)."""

    def __init__(self) -> None:
        self.events: list[tuple] = []

    def startElement(self, name: str, attrs: AttributesImpl) -> None:  # noqa: ANN001
        self.events.append(("start", name, dict(attrs)))

    def endElement(self, name: str) -> None:
        self.events.append(("end", name))

    def characters(self, content: str) -> None:
        self.events.append(("chars", content))


def _require_content_handler(name: str, value: object) -> ContentHandler:
    """Return *value* when it is a :class:`ContentHandler`, else raise."""
    if not isinstance(value, ContentHandler):
        raise TypeError(f"{name} must be a ContentHandler")
    return value


def _require_sax_source(name: str, value: object) -> str | os.PathLike[str] | InputSource:
    """Return *value* when it is a str/path-like/InputSource, else raise."""
    if isinstance(value, InputSource):
        return value
    if isinstance(value, (str, os.PathLike)):
        return value
    raise TypeError(f"{name} must be a string, path-like object, or InputSource")


def create_input_source(source: object) -> InputSource:
    """Build an :class:`~xml.sax.xmlreader.InputSource` from *source*.

    *source* may be a filename, a path-like object, or an existing
    :class:`~xml.sax.xmlreader.InputSource` (returned unchanged). The new
    input source's system id is set to *source*'s filesystem path so relative
    references resolve against it.

    >>> create_input_source(123)
    Traceback (most recent call last):
    ...
    TypeError: source must be a string, path-like object, or InputSource
    """
    resolved = _require_sax_source("source", source)
    if isinstance(resolved, InputSource):
        return resolved
    input_source = InputSource()
    input_source.setSystemId(os.fspath(resolved))
    return input_source


def parse_xml_sax(source: object, handler: ContentHandler) -> None:
    """Parse an XML *source* using SAX, dispatching events to *handler*.

    *source* may be a filename, a path-like object, or an
    :class:`~xml.sax.xmlreader.InputSource`. *handler* must be a
    :class:`~xml.sax.handler.ContentHandler`; parsing streams the document and
    invokes its ``startElement``/``endElement``/``characters`` callbacks.

    >>> import tempfile, os
    >>> handler = _RecordingHandler()
    >>> with tempfile.TemporaryDirectory() as tmp:
    ...     path = os.path.join(tmp, "data.xml")
    ...     with open(path, "wb") as fh:
    ...         _ = fh.write(b'<root><child a="1">text</child></root>')
    ...     parse_xml_sax(path, handler)
    >>> handler.events[0]
    ('start', 'root', {})
    >>> handler.events[1]
    ('start', 'child', {'a': '1'})
    >>> handler.events[2]
    ('chars', 'text')
    >>> handler.events[3]
    ('end', 'child')
    >>> handler.events[4]
    ('end', 'root')

    Raises:
        TypeError: If *source* is not a string, path-like object, or
            :class:`~xml.sax.xmlreader.InputSource`, or if *handler* is not a
            :class:`ContentHandler`.
        xml.sax.SAXException: If the document is not well-formed XML.
    """
    import xml.sax

    xml.sax.parse(
        _require_sax_source("source", source),  # type: ignore[arg-type]
        _require_content_handler("handler", handler),
    )


def parse_xml_string(string: str, handler: ContentHandler) -> None:
    """Parse an XML *string* using SAX, dispatching events to *handler*.

    >>> handler = _RecordingHandler()
    >>> parse_xml_string('<root><child a="1">text</child></root>', handler)
    >>> handler.events[0]
    ('start', 'root', {})
    >>> handler.events[1]
    ('start', 'child', {'a': '1'})
    >>> handler.events[2]
    ('chars', 'text')
    >>> handler.events[3]
    ('end', 'child')
    >>> handler.events[4]
    ('end', 'root')

    Raises:
        TypeError: If *string* is not a string, or if *handler* is not a
            :class:`ContentHandler`.
        xml.sax.SAXException: If *string* is not well-formed XML.
    """
    if not isinstance(string, str):
        raise TypeError("string must be a string")
    import xml.sax

    xml.sax.parseString(string, _require_content_handler("handler", handler))


if __name__ == "__main__":
    import doctest

    doctest.testmod()
