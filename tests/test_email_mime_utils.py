"""Tests for email_mime_utils."""

import unittest
from email.mime.application import MIMEApplication
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.message import MIMEMessage
from email.mime.multipart import MIMEMultipart
from email.mime.nonmultipart import MIMENonMultipart
from email.mime.text import MIMEText

from email_mime_utils import (
    make_attachment,
    make_html_part,
    make_multipart,
    make_text_part,
    set_content_disposition,
)


class TestReexports(unittest.TestCase):
    def test_reexports_are_the_stdlib_objects(self) -> None:
        import email.mime.application as stdlib_application
        import email.mime.audio as stdlib_audio
        import email.mime.base as stdlib_base
        import email.mime.image as stdlib_image
        import email.mime.message as stdlib_message
        import email.mime.multipart as stdlib_multipart
        import email.mime.nonmultipart as stdlib_nonmultipart
        import email.mime.text as stdlib_text

        self.assertIs(MIMEApplication, stdlib_application.MIMEApplication)
        self.assertIs(MIMEAudio, stdlib_audio.MIMEAudio)
        self.assertIs(MIMEBase, stdlib_base.MIMEBase)
        self.assertIs(MIMEImage, stdlib_image.MIMEImage)
        self.assertIs(MIMEMessage, stdlib_message.MIMEMessage)
        self.assertIs(MIMEMultipart, stdlib_multipart.MIMEMultipart)
        self.assertIs(MIMENonMultipart, stdlib_nonmultipart.MIMENonMultipart)
        self.assertIs(MIMEText, stdlib_text.MIMEText)


class TestMakeTextPart(unittest.TestCase):
    def test_builds_plain_text_part(self) -> None:
        part = make_text_part("hello")
        self.assertIsInstance(part, MIMEText)
        self.assertEqual(part.get_content_type(), "text/plain")
        self.assertEqual(part.get_payload(decode=True), b"hello")

    def test_builds_html_part_with_charset(self) -> None:
        part = make_text_part("<b>hi</b>", subtype="html", charset="utf-8")
        self.assertEqual(part.get_content_type(), "text/html")
        self.assertEqual(part.get_content_charset(), "utf-8")

    def test_none_charset_is_allowed(self) -> None:
        part = make_text_part("plain", charset=None)
        self.assertEqual(part.get_content_type(), "text/plain")

    def test_rejects_non_str_text(self) -> None:
        with self.assertRaises(TypeError):
            make_text_part(123)  # type: ignore[arg-type]

    def test_rejects_non_str_subtype(self) -> None:
        with self.assertRaises(TypeError):
            make_text_part("x", subtype=1)  # type: ignore[arg-type]

    def test_rejects_non_str_charset(self) -> None:
        with self.assertRaises(TypeError):
            make_text_part("x", charset=5)  # type: ignore[arg-type]

    def test_rejects_unknown_subtype(self) -> None:
        with self.assertRaises(ValueError):
            make_text_part("x", subtype="bogus")


class TestMakeHtmlPart(unittest.TestCase):
    def test_builds_html_part(self) -> None:
        part = make_html_part("<i>hi</i>")
        self.assertIsInstance(part, MIMEText)
        self.assertEqual(part.get_content_type(), "text/html")
        self.assertEqual(part.get_payload(decode=True), b"<i>hi</i>")

    def test_rejects_non_str_html(self) -> None:
        with self.assertRaises(TypeError):
            make_html_part(123)  # type: ignore[arg-type]

    def test_rejects_non_str_charset(self) -> None:
        with self.assertRaises(TypeError):
            make_html_part("<b>x</b>", charset=5)  # type: ignore[arg-type]


class TestMakeMultipart(unittest.TestCase):
    def test_builds_multipart_with_parts(self) -> None:
        container = make_multipart(
            make_text_part("body"), make_html_part("<b>body</b>"),
            subtype="alternative",
        )
        self.assertIsInstance(container, MIMEMultipart)
        self.assertEqual(container.get_content_type(), "multipart/alternative")
        self.assertEqual(len(container.get_payload()), 2)

    def test_default_subtype_is_mixed(self) -> None:
        container = make_multipart(make_text_part("x"))
        self.assertEqual(container.get_content_type(), "multipart/mixed")

    def test_empty_multipart_is_allowed(self) -> None:
        container = make_multipart(subtype="related")
        self.assertEqual(len(container.get_payload()), 0)

    def test_rejects_non_str_subtype(self) -> None:
        with self.assertRaises(TypeError):
            make_multipart(subtype=1)  # type: ignore[arg-type]

    def test_rejects_empty_subtype(self) -> None:
        with self.assertRaises(ValueError):
            make_multipart(subtype="")


class TestMakeAttachment(unittest.TestCase):
    def test_builds_octet_stream_attachment(self) -> None:
        part = make_attachment(b"\x00\x01\x02")
        self.assertIsInstance(part, MIMEBase)
        self.assertEqual(part.get_content_type(), "application/octet-stream")
        self.assertEqual(part.get_payload(decode=True), b"\x00\x01\x02")

    def test_records_filename(self) -> None:
        part = make_attachment(b"data", filename="data.bin")
        self.assertEqual(part.get_filename(), "data.bin")
        self.assertEqual(part.get_content_disposition(), "attachment")

    def test_accepts_bytearray_and_memoryview(self) -> None:
        part = make_attachment(bytearray(b"abc"))
        self.assertEqual(part.get_payload(decode=True), b"abc")
        part2 = make_attachment(memoryview(b"xyz"))
        self.assertEqual(part2.get_payload(decode=True), b"xyz")

    def test_custom_content_type(self) -> None:
        part = make_attachment(b"%PDF-1.4", content_type="application/pdf")
        self.assertEqual(part.get_content_type(), "application/pdf")
        self.assertEqual(part.get_payload(decode=True), b"%PDF-1.4")

    def test_rejects_non_bytes_data(self) -> None:
        with self.assertRaises(TypeError):
            make_attachment("not bytes")  # type: ignore[arg-type]

    def test_rejects_non_str_filename(self) -> None:
        with self.assertRaises(TypeError):
            make_attachment(b"x", filename=5)  # type: ignore[arg-type]

    def test_rejects_non_str_content_type(self) -> None:
        with self.assertRaises(TypeError):
            make_attachment(b"x", content_type=5)  # type: ignore[arg-type]

    def test_rejects_empty_content_type(self) -> None:
        with self.assertRaises(ValueError):
            make_attachment(b"x", content_type="")

    def test_rejects_content_type_without_slash(self) -> None:
        with self.assertRaises(ValueError):
            make_attachment(b"x", content_type="application")


class TestSetContentDisposition(unittest.TestCase):
    def test_sets_inline_disposition(self) -> None:
        part = make_text_part("body")
        result = set_content_disposition(part, "inline")
        self.assertIs(result, part)
        self.assertEqual(part.get_content_disposition(), "inline")

    def test_sets_attachment_with_filename(self) -> None:
        part = make_text_part("body")
        set_content_disposition(part, "attachment", filename="report.txt")
        self.assertEqual(part.get_content_disposition(), "attachment")
        self.assertEqual(part.get_filename(), "report.txt")

    def test_rejects_non_mimebase_part(self) -> None:
        with self.assertRaises(TypeError):
            set_content_disposition(object(), "inline")  # type: ignore[arg-type]

    def test_rejects_non_str_disposition(self) -> None:
        part = make_text_part("body")
        with self.assertRaises(TypeError):
            set_content_disposition(part, 1)  # type: ignore[arg-type]

    def test_rejects_non_str_filename(self) -> None:
        part = make_text_part("body")
        with self.assertRaises(TypeError):
            set_content_disposition(part, "inline", filename=5)  # type: ignore[arg-type]

    def test_rejects_unknown_disposition(self) -> None:
        part = make_text_part("body")
        with self.assertRaises(ValueError):
            set_content_disposition(part, "bogus")


if __name__ == "__main__":
    unittest.main()
