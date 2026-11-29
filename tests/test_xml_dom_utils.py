"""Unit tests for xml_dom_utils module."""

import tempfile
import unittest
from xml.dom.minidom import Document, Element, Node, NodeList

from xml_dom_utils import (
    create_comment,
    create_cdata_section,
    create_document,
    create_element,
    create_text_node,
    get_attribute,
    get_dom_implementation,
    get_element_by_id,
    get_elements_by_tag_name,
    get_elements_by_tag_name_ns,
    has_attribute,
    node_to_string,
    normalize_document,
    parse,
    parse_string,
    pretty_print,
    remove_attribute,
    set_attribute,
)

SIMPLE_XML = '<root><child id="first">text</child><child id="second">more</child></root>'


class TestParseString(unittest.TestCase):
    def test_parses_valid_xml(self):
        doc = parse_string(SIMPLE_XML)
        self.assertIsInstance(doc, Document)
        self.assertEqual(doc.documentElement.tagName, "root")

    def test_child_elements(self):
        doc = parse_string(SIMPLE_XML)
        children = doc.documentElement.getElementsByTagName("child")
        self.assertEqual(len(children), 2)
        self.assertEqual(children[0].getAttribute("id"), "first")
        self.assertEqual(children[0].firstChild.data, "text")

    def test_invalid_xml_raises(self):
        with self.assertRaises(Exception):
            parse_string("<root>")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            parse_string(123)  # type: ignore[arg-type]


class TestParse(unittest.TestCase):
    def test_parses_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as fh:
            fh.write(SIMPLE_XML)
            path = fh.name
        try:
            doc = parse(path)
            self.assertIsInstance(doc, Document)
            self.assertEqual(doc.documentElement.tagName, "root")
        finally:
            import os

            os.remove(path)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            parse(123)  # type: ignore[arg-type]


class TestGetDOMImplementation(unittest.TestCase):
    def test_returns_implementation(self):
        impl = get_dom_implementation()
        self.assertIsInstance(impl, type(get_dom_implementation()))
        self.assertTrue(impl.hasFeature("XML", "1.0"))


class TestCreateDocument(unittest.TestCase):
    def test_creates_empty_document(self):
        doc = create_document()
        self.assertIsInstance(doc, Document)
        self.assertIsNone(doc.documentElement)

    def test_creates_document_with_root(self):
        doc = create_document(None, "root")
        self.assertIsInstance(doc, Document)
        self.assertIsNotNone(doc.documentElement)
        self.assertEqual(doc.documentElement.tagName, "root")

    def test_creates_document_with_namespace(self):
        doc = create_document("http://example.com/ns", "ns:root")
        self.assertIsNotNone(doc.documentElement)
        self.assertEqual(doc.documentElement.tagName, "ns:root")
        self.assertEqual(doc.documentElement.namespaceURI, "http://example.com/ns")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            create_document(namespace_uri=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_document(qualified_name=123)  # type: ignore[arg-type]


class TestCreateElement(unittest.TestCase):
    def test_creates_element(self):
        doc = create_document()
        elem = create_element(doc, "child")
        self.assertIsInstance(elem, Element)
        self.assertEqual(elem.tagName, "child")

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            create_element(doc, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_element("not a document", "tag")  # type: ignore[arg-type]


class TestCreateTextNode(unittest.TestCase):
    def test_creates_text_node(self):
        doc = create_document()
        text = create_text_node(doc, "hello")
        self.assertEqual(text.data, "hello")
        self.assertEqual(text.nodeType, Node.TEXT_NODE)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            create_text_node(doc, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_text_node("not a document", "text")  # type: ignore[arg-type]


class TestCreateComment(unittest.TestCase):
    def test_creates_comment(self):
        doc = create_document()
        comment = create_comment(doc, " a comment ")
        self.assertEqual(comment.data, " a comment ")
        self.assertEqual(comment.nodeType, Node.COMMENT_NODE)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            create_comment(doc, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_comment("not a document", "text")  # type: ignore[arg-type]


class TestCreateCDATASection(unittest.TestCase):
    def test_creates_cdata_section(self):
        doc = create_document()
        cdata = create_cdata_section(doc, "<unescaped>")
        self.assertEqual(cdata.data, "<unescaped>")
        self.assertEqual(cdata.nodeType, Node.CDATA_SECTION_NODE)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            create_cdata_section(doc, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_cdata_section("not a document", "text")  # type: ignore[arg-type]


class TestGetElementById(unittest.TestCase):
    def test_finds_element_by_id(self):
        doc = parse_string('<root><child id="target"/></root>')
        elem = get_element_by_id(doc, "target")
        self.assertIsNotNone(elem)
        self.assertEqual(elem.getAttribute("id"), "target")

    def test_returns_none_when_missing(self):
        doc = parse_string("<root/>")
        self.assertIsNone(get_element_by_id(doc, "missing"))

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            get_element_by_id(doc, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_element_by_id("not a document", "id")  # type: ignore[arg-type]


class TestGetElementsByTagName(unittest.TestCase):
    def test_finds_elements(self):
        doc = parse_string(SIMPLE_XML)
        children = get_elements_by_tag_name(doc.documentElement, "child")
        self.assertIsInstance(children, NodeList)
        self.assertEqual(len(children), 2)

    def test_returns_empty_for_missing(self):
        doc = parse_string("<root/>")
        result = get_elements_by_tag_name(doc.documentElement, "missing")
        self.assertEqual(len(result), 0)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            get_elements_by_tag_name(doc.documentElement, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_elements_by_tag_name("not an element", "tag")  # type: ignore[arg-type]


class TestGetElementsByTagNameNS(unittest.TestCase):
    def test_finds_elements_by_namespace(self):
        doc = create_document("http://example.com/ns", "ns:root")
        root = doc.documentElement
        children = get_elements_by_tag_name_ns(root, "http://example.com/ns", "root")
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].tagName, "ns:root")

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            get_elements_by_tag_name_ns(doc.documentElement, 123, "tag")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_elements_by_tag_name_ns(doc.documentElement, "ns", 123)  # type: ignore[arg-type]


class TestGetSetRemoveAttribute(unittest.TestCase):
    def test_get_attribute(self):
        doc = parse_string('<root id="main"/>')
        self.assertEqual(get_attribute(doc.documentElement, "id"), "main")

    def test_get_attribute_default(self):
        doc = parse_string("<root/>")
        self.assertIsNone(get_attribute(doc.documentElement, "missing"))
        self.assertEqual(get_attribute(doc.documentElement, "missing", default="n/a"), "n/a")

    def test_set_attribute(self):
        doc = create_document()
        elem = create_element(doc, "node")
        set_attribute(elem, "key", "value")
        self.assertEqual(elem.getAttribute("key"), "value")

    def test_remove_attribute(self):
        doc = parse_string('<root id="main"/>')
        remove_attribute(doc.documentElement, "id")
        self.assertFalse(doc.documentElement.hasAttribute("id"))

    def test_has_attribute(self):
        doc = parse_string('<root id="main"/>')
        self.assertTrue(has_attribute(doc.documentElement, "id"))
        self.assertFalse(has_attribute(doc.documentElement, "class"))

    def test_type_errors(self):
        doc = create_document()
        elem = create_element(doc, "node")
        with self.assertRaises(TypeError):
            get_attribute(elem, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_attribute(elem, "k", default=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            set_attribute(elem, "k", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            set_attribute(elem, 123, "v")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            remove_attribute(elem, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            has_attribute(elem, 123)  # type: ignore[arg-type]


class TestNodeToString(unittest.TestCase):
    def test_serializes_to_string(self):
        doc = create_document(None, "root")
        result = node_to_string(doc.documentElement)
        self.assertIn("<root/>", result)

    def test_serializes_to_bytes(self):
        doc = create_document(None, "root")
        result = node_to_string(doc.documentElement, encoding="utf-8")
        self.assertIsInstance(result, bytes)
        self.assertIn(b"<root/>", result)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            node_to_string("not a node")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            node_to_string(doc.documentElement, encoding=123)  # type: ignore[arg-type]


class TestPrettyPrint(unittest.TestCase):
    def test_pretty_prints_string(self):
        doc = parse_string("<root><child/></root>")
        result = pretty_print(doc)
        self.assertIn("  <child/>", result)

    def test_pretty_prints_bytes(self):
        doc = parse_string("<root><child/></root>")
        result = pretty_print(doc, encoding="utf-8")
        self.assertIsInstance(result, bytes)

    def test_custom_indent(self):
        doc = parse_string("<root><child/></root>")
        result = pretty_print(doc, indent="    ")
        self.assertIn("    <child/>", result)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            pretty_print("not a node")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pretty_print(doc.documentElement, indent=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pretty_print(doc.documentElement, newl=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pretty_print(doc.documentElement, encoding=123)  # type: ignore[arg-type]


class TestNormalizeDocument(unittest.TestCase):
    def test_normalizes_document(self):
        doc = parse_string("<root>hello<child/> world</root>")
        normalize_document(doc)
        self.assertIsInstance(doc, Document)

    def test_type_errors(self):
        doc = create_document()
        with self.assertRaises(TypeError):
            normalize_document("not a document")  # type: ignore[arg-type]


class TestXmlDomTypeErrorContracts(unittest.TestCase):
    """Cover remaining TypeError branches for element/document validation."""

    def test_create_element_rejects_non_document(self):
        with self.assertRaises(TypeError):
            create_element("not a document", "tag")  # type: ignore[arg-type]

    def test_create_text_node_rejects_non_document(self):
        with self.assertRaises(TypeError):
            create_text_node("not a document", "text")  # type: ignore[arg-type]

    def test_create_comment_rejects_non_document(self):
        with self.assertRaises(TypeError):
            create_comment("not a document", "text")  # type: ignore[arg-type]

    def test_create_cdata_section_rejects_non_document(self):
        with self.assertRaises(TypeError):
            create_cdata_section("not a document", "text")  # type: ignore[arg-type]

    def test_get_element_by_id_rejects_non_document(self):
        with self.assertRaises(TypeError):
            get_element_by_id("not a document", "id")  # type: ignore[arg-type]

    def test_get_elements_by_tag_name_rejects_non_element(self):
        with self.assertRaises(TypeError):
            get_elements_by_tag_name("not an element", "tag")  # type: ignore[arg-type]

    def test_get_elements_by_tag_name_ns_rejects_non_element(self):
        with self.assertRaises(TypeError):
            get_elements_by_tag_name_ns("not an element", "ns", "tag")  # type: ignore[arg-type]

    def test_get_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            get_attribute("not an element", "name")  # type: ignore[arg-type]

    def test_set_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            set_attribute("not an element", "name", "value")  # type: ignore[arg-type]

    def test_remove_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            remove_attribute("not an element", "name")  # type: ignore[arg-type]

    def test_has_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            has_attribute("not an element", "name")  # type: ignore[arg-type]

    def test_node_to_string_rejects_non_node(self):
        with self.assertRaises(TypeError):
            node_to_string("not a node")  # type: ignore[arg-type]

    def test_pretty_print_rejects_non_node(self):
        with self.assertRaises(TypeError):
            pretty_print("not a node")  # type: ignore[arg-type]

    def test_normalize_document_rejects_non_document(self):
        with self.assertRaises(TypeError):
            normalize_document("not a document")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()