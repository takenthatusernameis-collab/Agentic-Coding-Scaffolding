"""Tests for xml_sax_utils."""

import os
import tempfile
import unittest
from xml.sax import SAXException, SAXParseException
from xml.sax.handler import ContentHandler

from xml_sax_utils import (
    ContentHandler as ReexportedContentHandler,
    ErrorHandler,
    InputSource,
    SAXException as ReexportedSAXException,
    SAXParseException as ReexportedSAXParseException,
    create_input_source,
    make_parser,
    parse_xml_sax,
    parse_xml_string,
)


class _RecordingHandler(ContentHandler):
    """A :class:`ContentHandler` that records SAX events."""

    def __init__(self) -> None:
        self.events: list = []

    def startElement(self, name, attrs):  # noqa: ANN001
        self.events.append(("start", name, dict(attrs)))

    def endElement(self, name):  # noqa: ANN001
        self.events.append(("end", name))

    def characters(self, content):  # noqa: ANN001
        self.events.append(("chars", content))


class TestXmlSaxUtils(unittest.TestCase):
    def test_reexport_identity(self):
        import xml_sax_utils as mod

        self.assertIs(mod.ContentHandler, ContentHandler)
        self.assertIs(mod.ErrorHandler, ErrorHandler)
        self.assertIs(mod.InputSource, InputSource)
        self.assertIs(mod.SAXException, SAXException)
        self.assertIs(mod.SAXParseException, SAXParseException)

    def test_parse_xml_string_records_events(self):
        handler = _RecordingHandler()
        parse_xml_string('<root><child a="1">text</child></root>', handler)
        self.assertEqual(handler.events[0], ("start", "root", {}))
        self.assertEqual(handler.events[1], ("start", "child", {"a": "1"}))
        self.assertEqual(handler.events[2], ("chars", "text"))
        self.assertEqual(handler.events[3], ("end", "child"))
        self.assertEqual(handler.events[4], ("end", "root"))

    def test_parse_xml_string_rejects_bad_string(self):
        handler = _RecordingHandler()
        with self.assertRaises(TypeError):
            parse_xml_string(123, handler)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_xml_string(b"<root/>", handler)  # type: ignore[arg-type]

    def test_parse_xml_string_rejects_bad_handler(self):
        with self.assertRaises(TypeError):
            parse_xml_string("<root/>", "not a handler")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_xml_string("<root/>", 42)  # type: ignore[arg-type]

    def test_parse_xml_string_rejects_malformed_xml(self):
        handler = _RecordingHandler()
        with self.assertRaises((SAXException, SAXParseException)):
            parse_xml_string("<root>", handler)

    def test_parse_xml_sax_roundtrip(self):
        handler = _RecordingHandler()
        path = tempfile.mktemp(suffix=".xml")
        try:
            with open(path, "w") as fh:
                fh.write("<root><child>text</child></root>")
            parse_xml_sax(path, handler)
            self.assertEqual(handler.events[0], ("start", "root", {}))
            self.assertEqual(handler.events[1], ("start", "child", {}))
            self.assertEqual(handler.events[2], ("chars", "text"))
            self.assertEqual(handler.events[3], ("end", "child"))
            self.assertEqual(handler.events[4], ("end", "root"))
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_parse_xml_sax_rejects_bad_source(self):
        handler = _RecordingHandler()
        with self.assertRaises(TypeError):
            parse_xml_sax(123, handler)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            parse_xml_sax(b"<root/>", handler)  # type: ignore[arg-type]

    def test_parse_xml_sax_rejects_bad_handler(self):
        with self.assertRaises(TypeError):
            parse_xml_sax("<root/>", "not a handler")  # type: ignore[arg-type]

    def test_create_input_source(self):
        source = create_input_source("/path/to/document.xml")
        self.assertIsInstance(source, InputSource)

    def test_create_input_source_rejects_invalid(self):
        with self.assertRaises(TypeError):
            create_input_source(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_input_source(b"<root/>")  # type: ignore[arg-type]

    def test_make_parser_returns_parser(self):
        parser = make_parser()
        self.assertIsNotNone(parser)


if __name__ == "__main__":
    unittest.main()
