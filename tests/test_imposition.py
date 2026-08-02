import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from pdf_signature_imposer import build_signature_sheets, impose_pdf


class SignaturePlanTests(unittest.TestCase):
    def test_eight_page_signature_order(self):
        signatures = build_signature_sheets(page_count=8, sheets_per_signature=2)

        self.assertEqual(len(signatures), 1)
        self.assertEqual(signatures[0][0].front_left, 7)
        self.assertEqual(signatures[0][0].front_right, 0)
        self.assertEqual(signatures[0][0].back_left, 1)
        self.assertEqual(signatures[0][0].back_right, 6)
        self.assertEqual(signatures[0][1].front_left, 5)
        self.assertEqual(signatures[0][1].front_right, 2)
        self.assertEqual(signatures[0][1].back_left, 3)
        self.assertEqual(signatures[0][1].back_right, 4)

    def test_pads_last_signature_with_blanks(self):
        signatures = build_signature_sheets(page_count=5, sheets_per_signature=2)

        self.assertIsNone(signatures[0][0].front_left)
        self.assertEqual(signatures[0][0].front_right, 0)


class PdfOutputTests(unittest.TestCase):
    def test_impose_writes_combined_and_split_pdfs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "source.pdf"
            writer = PdfWriter()
            for _ in range(5):
                writer.add_blank_page(width=200, height=300)
            with source.open("wb") as file:
                writer.write(file)

            output = tmp_path / "out" / "booklet.pdf"
            written = impose_pdf(
                source,
                output,
                sheets_per_signature=2,
                paper="source-spread",
                split_signatures=True,
            )

            self.assertEqual(written[0], output)
            self.assertTrue(output.exists())
            self.assertTrue((tmp_path / "out" / "signatures" / "booklet-signature-001.pdf").exists())
            imposed = PdfReader(str(output))
            self.assertEqual(len(imposed.pages), 4)
            self.assertEqual(float(imposed.pages[0].mediabox.width), 400)
            self.assertEqual(float(imposed.pages[0].mediabox.height), 300)

    def test_can_impose_page_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "source.pdf"
            writer = PdfWriter()
            for _ in range(20):
                writer.add_blank_page(width=200, height=300)
            with source.open("wb") as file:
                writer.write(file)

            output = tmp_path / "range.pdf"
            impose_pdf(
                source,
                output,
                sheets_per_signature=2,
                from_page=3,
                to_page=10,
            )

            imposed = PdfReader(str(output))
            self.assertEqual(len(imposed.pages), 4)


if __name__ == "__main__":
    unittest.main()
