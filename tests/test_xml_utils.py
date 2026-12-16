"""Unit tests for xml_utils module."""

import io
import tempfile
import unittest
import xml.etree.ElementTree as ET

from xml_utils import (
    add_child,
    build_xml,
    canonicalize,
    create_sub_element,
    dict_to_element,
    element_to_dict,
    find_element,
    find_elements,
    get_attribute,
    get_element_text,
    indent,
    iterparse,
    parse_xml,
    parse_xml_string,
    set_attribute,
    set_element_text,
    tostringlist,
    validate_well_formed,
    xml_to_string,
)

SIMPLE_XML = '<root><child a="1">text</child><child a="2">more</child></root>'


class TestParseXmlString(unittest.TestCase):
    def test_parses_valid_xml(self):
        root = parse_xml_string(SIMPLE_XML)
        self.assertIsInstance(root, ET.Element)
        self.assertEqual(root.tag, "root")

    def test_child_attributes_and_text(self):
        root = parse_xml_string(SIMPLE_XML)
        first = root.find("child")
        self.assertIsNotNone(first)
        self.assertEqual(first.get("a"), "1")
        self.assertEqual(first.text, "text")

    def test_invalid_xml_raises(self):
        with self.assertRaises(ET.ParseError):
            parse_xml_string("<root>")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            parse_xml_string(123)  # type: ignore[arg-type]


class TestParseXml(unittest.TestCase):
    def test_parses_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as fh:
            fh.write(SIMPLE_XML)
            path = fh.name
        try:
            tree = parse_xml(path)
            self.assertIsInstance(tree, ET.ElementTree)
            self.assertEqual(tree.getroot().tag, "root")
        finally:
            import os

            os.remove(path)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            parse_xml(123)  # type: ignore[arg-type]


class TestBuildXml(unittest.TestCase):
    def test_builds_element_with_tag_and_text(self):
        element = build_xml("greeting", text="hello")
        self.assertEqual(element.tag, "greeting")
        self.assertEqual(element.text, "hello")

    def test_builds_element_with_attributes(self):
        element = build_xml("node", id="42", active="true")
        self.assertEqual(element.get("id"), "42")
        self.assertEqual(element.get("active"), "true")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            build_xml(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            build_xml("node", text=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            build_xml("node", id=123)  # type: ignore[arg-type]


class TestAddChild(unittest.TestCase):
    def test_appends_child(self):
        parent = build_xml("parent")
        child = build_xml("child")
        add_child(parent, child)
        self.assertEqual(len(parent), 1)
        self.assertEqual(parent[0].tag, "child")

    def test_type_errors(self):
        parent = build_xml("parent")
        with self.assertRaises(TypeError):
            add_child(parent, "not an element")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            add_child("not an element", build_xml("child"))  # type: ignore[arg-type]


class TestCreateSubElement(unittest.TestCase):
    def test_creates_and_appends_sub_element(self):
        parent = build_xml("parent")
        child = create_sub_element(parent, "child", text="hi", id="42")
        self.assertIsInstance(child, ET.Element)
        self.assertEqual(child.tag, "child")
        self.assertEqual(child.text, "hi")
        self.assertEqual(child.get("id"), "42")
        self.assertEqual(len(parent), 1)
        self.assertIs(parent[0], child)

    def test_creates_sub_element_without_text_or_attributes(self):
        parent = build_xml("parent")
        child = create_sub_element(parent, "leaf")
        self.assertEqual(child.tag, "leaf")
        self.assertIsNone(child.text)
        self.assertEqual(child.attrib, {})
        self.assertEqual(len(parent), 1)

    def test_type_errors(self):
        parent = build_xml("parent")
        with self.assertRaises(TypeError):
            create_sub_element("not an element", "child")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_sub_element(parent, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_sub_element(parent, "child", text=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            create_sub_element(parent, "child", id=123)  # type: ignore[arg-type]


class TestSetGetAttribute(unittest.TestCase):
    def test_set_and_get_attribute(self):
        element = build_xml("node")
        set_attribute(element, "key", "value")
        self.assertEqual(get_attribute(element, "key"), "value")

    def test_get_attribute_default(self):
        element = build_xml("node")
        self.assertIsNone(get_attribute(element, "missing"))
        self.assertEqual(get_attribute(element, "missing", default="n/a"), "n/a")

    def test_type_errors(self):
        element = build_xml("node")
        with self.assertRaises(TypeError):
            set_attribute(element, "k", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_attribute(element, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_attribute(element, "k", default=123)  # type: ignore[arg-type]


class TestElementToDict(unittest.TestCase):
    def test_converts_element_to_dict(self):
        root = parse_xml_string(SIMPLE_XML)
        d = element_to_dict(root)
        self.assertEqual(d["tag"], "root")
        self.assertEqual(d["attributes"], {})
        self.assertEqual(len(d["children"]), 2)
        self.assertEqual(d["children"][0]["tag"], "child")
        self.assertEqual(d["children"][0]["attributes"], {"a": "1"})
        self.assertEqual(d["children"][0]["text"], "text")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            element_to_dict("not an element")  # type: ignore[arg-type]


class TestDictToElement(unittest.TestCase):
    def test_rebuilds_element_from_dict(self):
        root = parse_xml_string(SIMPLE_XML)
        d = element_to_dict(root)
        rebuilt = dict_to_element("root", d)
        self.assertEqual(rebuilt.tag, "root")
        self.assertEqual(len(rebuilt), 2)
        self.assertEqual(rebuilt[0].get("a"), "1")
        self.assertEqual(rebuilt[0].text, "text")

    def test_roundtrip_preserves_structure(self):
        root = parse_xml_string("<outer><inner>value</inner></outer>")
        d = element_to_dict(root)
        rebuilt = dict_to_element(d["tag"], d)
        self.assertEqual(xml_to_string(rebuilt), xml_to_string(root))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            dict_to_element(123, {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dict_to_element("tag", "not a dict")  # type: ignore[arg-type]


class TestFindElements(unittest.TestCase):
    def test_finds_matching_elements(self):
        root = parse_xml_string(SIMPLE_XML)
        children = find_elements(root, "child")
        self.assertEqual(len(children), 2)
        self.assertEqual([c.get("a") for c in children], ["1", "2"])

    def test_type_errors(self):
        root = build_xml("root")
        with self.assertRaises(TypeError):
            find_elements(root, 123)  # type: ignore[arg-type]


class TestFindElement(unittest.TestCase):
    def test_finds_first_matching_element(self):
        root = parse_xml_string(SIMPLE_XML)
        child = find_element(root, "child")
        self.assertIsNotNone(child)
        self.assertEqual(child.get("a"), "1")

    def test_returns_none_when_missing(self):
        root = build_xml("root")
        self.assertIsNone(find_element(root, "missing"))

    def test_type_errors(self):
        root = build_xml("root")
        with self.assertRaises(TypeError):
            find_element(root, 123)  # type: ignore[arg-type]


class TestGetSetElementText(unittest.TestCase):
    def test_get_element_text(self):
        root = parse_xml_string(SIMPLE_XML)
        self.assertEqual(get_element_text(root, "child"), "text")

    def test_get_element_text_default(self):
        root = build_xml("root")
        self.assertIsNone(get_element_text(root, "missing"))
        self.assertEqual(get_element_text(root, "missing", default="n/a"), "n/a")

    def test_set_element_text(self):
        element = build_xml("node")
        set_element_text(element, "new text")
        self.assertEqual(element.text, "new text")

    def test_type_errors(self):
        root = build_xml("root")
        with self.assertRaises(TypeError):
            get_element_text(root, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            get_element_text(root, "child", default=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            set_element_text(root, 123)  # type: ignore[arg-type]


class TestXmlToString(unittest.TestCase):
    def test_serializes_element(self):
        element = build_xml("empty")
        self.assertEqual(xml_to_string(element, xml_declaration=False), "<empty />")

    def test_serializes_with_children(self):
        parent = build_xml("parent")
        add_child(parent, build_xml("child", text="hi"))
        result = xml_to_string(parent, xml_declaration=False)
        self.assertIn("<child>hi</child>", result)

    def test_type_errors(self):
        element = build_xml("node")
        with self.assertRaises(TypeError):
            xml_to_string(element, xml_declaration="yes")  # type: ignore[arg-type]


class TestValidateWellFormed(unittest.TestCase):
    def test_valid_xml_returns_true(self):
        self.assertTrue(validate_well_formed("<root/>"))
        self.assertTrue(validate_well_formed(SIMPLE_XML))

    def test_invalid_xml_returns_false(self):
        self.assertFalse(validate_well_formed("<root>"))
        self.assertFalse(validate_well_formed("not xml at all"))

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            validate_well_formed(123)  # type: ignore[arg-type]


class TestIterparse(unittest.TestCase):
    def test_default_events_yield_end_pairs(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".xml", delete=False
        ) as fh:
            fh.write(SIMPLE_XML)
            path = fh.name
        try:
            pairs = [(event, elem.tag) for event, elem in iterparse(path)]
            self.assertEqual(
                pairs,
                [
                    ("end", "child"),
                    ("end", "child"),
                    ("end", "root"),
                ],
            )
        finally:
            import os

            os.remove(path)

    def test_start_and_end_events(self):
        source = io.StringIO("<root><child>text</child></root>")
        pairs = [
            (event, elem.tag)
            for event, elem in iterparse(source, events=["start", "end"])
        ]
        self.assertEqual(
            pairs,
            [
                ("start", "root"),
                ("start", "child"),
                ("end", "child"),
                ("end", "root"),
            ],
        )

    def test_accepts_path_like_source(self):
        import pathlib

        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "doc.xml"
            path.write_text("<root/>")
            pairs = [(event, elem.tag) for event, elem in iterparse(path)]
            self.assertEqual(pairs, [("end", "root")])

    def test_rejects_non_source(self):
        with self.assertRaises(TypeError):
            iterparse(123)  # type: ignore[arg-type]

    def test_rejects_string_events(self):
        source = io.StringIO("<root/>")
        with self.assertRaises(TypeError):
            iterparse(source, events="start")  # type: ignore[arg-type]

    def test_rejects_non_string_event_member(self):
        source = io.StringIO("<root/>")
        with self.assertRaises(TypeError):
            iterparse(source, events=[1])  # type: ignore[list-item]

    def test_rejects_unknown_event(self):
        source = io.StringIO("<root/>")
        with self.assertRaises(ValueError):
            iterparse(source, events=("bogus",))  # type: ignore[arg-type]

    def test_malformed_xml_raises_parse_error(self):
        source = io.StringIO("<root>")
        with self.assertRaises(ET.ParseError):
            list(iterparse(source))


class TestToStringList(unittest.TestCase):
    def test_unicode_chunks_join_to_document(self):
        parent = build_xml("parent")
        add_child(parent, build_xml("child", text="hi"))
        chunks = tostringlist(parent, encoding="unicode")
        self.assertIsInstance(chunks, list)
        self.assertTrue(all(isinstance(chunk, str) for chunk in chunks))
        self.assertEqual("".join(chunks), "<parent><child>hi</child></parent>")

    def test_default_returns_bytes_chunks(self):
        element = build_xml("empty")
        chunks = tostringlist(element)
        self.assertTrue(all(isinstance(chunk, bytes) for chunk in chunks))
        self.assertEqual(b"".join(chunks), b"<empty />")

    def test_matches_xml_to_string(self):
        root = parse_xml_string(SIMPLE_XML)
        joined = "".join(tostringlist(root, encoding="unicode"))
        self.assertEqual(joined, xml_to_string(root, xml_declaration=False))

    def test_rejects_non_element(self):
        with self.assertRaises(TypeError):
            tostringlist("not an element")  # type: ignore[arg-type]

    def test_rejects_non_string_encoding(self):
        element = build_xml("node")
        with self.assertRaises(TypeError):
            tostringlist(element, encoding=123)  # type: ignore[arg-type]


class TestIndent(unittest.TestCase):
    def test_indent_produces_pretty_printed_output(self):
        element = build_xml("root")
        _ = add_child(element, build_xml("child", text="hi"))
        self.assertIsNone(indent(element))
        self.assertEqual(
            xml_to_string(element, xml_declaration=False),
            "<root>\n  <child>hi</child>\n</root>",
        )

    def test_indent_custom_space(self):
        element = build_xml("root")
        _ = add_child(element, build_xml("child", text="hi"))
        indent(element, space="\t")
        self.assertEqual(
            xml_to_string(element, xml_declaration=False),
            "<root>\n\t<child>hi</child>\n</root>",
        )

    def test_indent_nested_structure(self):
        element = build_xml("root")
        child = build_xml("child", text="hi")
        _ = add_child(element, child)
        grandchild = build_xml("grandchild", text="deep")
        _ = add_child(child, grandchild)
        indent(element)
        result = xml_to_string(element, xml_declaration=False)
        self.assertEqual(
            result,
            "<root>\n  <child>hi<grandchild>deep</grandchild>\n  </child>\n</root>",
        )

    def test_rejects_non_element(self):
        with self.assertRaises(TypeError):
            indent("not an element")  # type: ignore[arg-type]

    def test_rejects_non_string_space(self):
        element = build_xml("node")
        with self.assertRaises(TypeError):
            indent(element, space=123)  # type: ignore[arg-type]


class TestCanonicalize(unittest.TestCase):
    def test_canonicalizes_basic_document(self):
        self.assertEqual(
            canonicalize("<root><child>hi</child></root>"),
            "<root><child>hi</child></root>",
        )

    def test_normalizes_empty_element_style(self):
        self.assertEqual(
            canonicalize("<root><child></child></root>"),
            canonicalize("<root><child/></root>"),
        )

    def test_keeps_comments_when_requested(self):
        self.assertEqual(
            canonicalize("<root><!--c--><child/></root>", with_comments=True),
            "<root><!--c--><child></child></root>",
        )

    def test_drops_comments_by_default(self):
        self.assertEqual(
            canonicalize("<root><!--c--><child/></root>"),
            "<root><child></child></root>",
        )

    def test_strip_text_removes_whitespace_only_nodes(self):
        self.assertEqual(
            canonicalize("<root>  <child/>  </root>", strip_text=True),
            "<root><child></child></root>",
        )

    def test_rejects_non_string_xml(self):
        with self.assertRaises(TypeError):
            canonicalize(123)  # type: ignore[arg-type]

    def test_rejects_non_bool_with_comments(self):
        with self.assertRaises(TypeError):
            canonicalize("<root/>", with_comments="yes")  # type: ignore[arg-type]

    def test_rejects_non_bool_strip_text(self):
        with self.assertRaises(TypeError):
            canonicalize("<root/>", strip_text=1)  # type: ignore[arg-type]

    def test_rejects_malformed_xml(self):
        with self.assertRaises(ET.ParseError):
            canonicalize("<root>")


class TestXmlTypeErrorContracts(unittest.TestCase):
    """Cover the remaining TypeError branches the existing suite skips.

    Every helper validates its Element argument first, then its scalar
    arguments. The existing tests exercise the scalar branches but leave the
    "not an Element" branch of several helpers untested, so a regression in
    those guards would not be caught. These tests pin the documented error
    contract for each uncovered branch.
    """

    def test_set_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            set_attribute("not an element", "k", "v")  # type: ignore[arg-type]

    def test_get_attribute_rejects_non_element(self):
        with self.assertRaises(TypeError):
            get_attribute("not an element", "k")  # type: ignore[arg-type]

    def test_dict_to_element_rejects_non_dict_attributes(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"attributes": "not a dict"})

    def test_dict_to_element_rejects_non_string_attribute_values(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"attributes": {"k": 1}})  # type: ignore[dict-item]

    def test_dict_to_element_rejects_non_string_attribute_keys(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"attributes": {1: "v"}})  # type: ignore[dict-item]

    def test_dict_to_element_rejects_non_string_text(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"text": 123})

    def test_dict_to_element_rejects_non_list_children(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"children": "not a list"})

    def test_dict_to_element_rejects_non_dict_child(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"children": ["not a dict"]})  # type: ignore[list-item]

    def test_dict_to_element_rejects_child_without_string_tag(self):
        with self.assertRaises(TypeError):
            dict_to_element("root", {"children": [{"tag": 123}]})  # type: ignore[dict-item]

    def test_find_elements_rejects_non_element(self):
        with self.assertRaises(TypeError):
            find_elements("not an element", "child")  # type: ignore[arg-type]

    def test_find_element_rejects_non_element(self):
        with self.assertRaises(TypeError):
            find_element("not an element", "child")  # type: ignore[arg-type]

    def test_get_element_text_rejects_non_element(self):
        with self.assertRaises(TypeError):
            get_element_text("not an element", "child")  # type: ignore[arg-type]

    def test_set_element_text_rejects_non_element(self):
        with self.assertRaises(TypeError):
            set_element_text("not an element", "text")  # type: ignore[arg-type]

    def test_xml_to_string_rejects_non_element(self):
        with self.assertRaises(TypeError):
            xml_to_string("not an element")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
