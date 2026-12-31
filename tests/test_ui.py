from docx import Document
from pypdf import PdfWriter

from app import ui


def test_extract_txt_and_delete_upload(tmp_path):
    path = tmp_path / "source & notes.txt"
    path.write_text("A source passage.", encoding="utf-8")

    text, status, pages = ui.extract_upload(str(path))

    assert text == "A source passage."
    assert "source &amp; notes.txt" in status
    assert "17 characters" in status
    assert pages == []
    assert not path.exists()


def test_extract_docx_and_delete_upload(tmp_path):
    path = tmp_path / "source.docx"
    document = Document()
    document.add_paragraph("A paragraph.")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Table cell"
    table.cell(0, 1).text = "Another cell"
    document.save(path)

    text, status, pages = ui.extract_upload(str(path))

    assert text == "A paragraph.\nTable cell\tAnother cell"
    assert "source.docx" in status
    assert pages == []
    assert not path.exists()


def test_empty_pdf_reports_no_selectable_text_and_deletes_upload(tmp_path):
    path = tmp_path / "empty.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    with path.open("wb") as file:
        writer.write(file)

    text, status, pages = ui.extract_upload(str(path))

    assert text == ""
    assert "No selectable text" in status
    assert "OCR" in status
    assert pages == []
    assert not path.exists()


def test_password_protected_pdf_is_rejected_and_deleted(tmp_path):
    path = tmp_path / "locked.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    writer.encrypt("secret")
    with path.open("wb") as file:
        writer.write(file)

    text, status, pages = ui.extract_upload(str(path))

    assert text == ""
    assert "Password-protected" in status
    assert pages == []
    assert not path.exists()


def test_oversized_text_is_not_truncated_and_can_be_trimmed(tmp_path):
    path = tmp_path / "long.txt"
    original = "x" * (ui.MAX_SOURCE_CHARS + 1)
    path.write_text(original, encoding="utf-8")

    text, status, pages = ui.extract_upload(str(path))

    assert text == original
    assert "50,000-character API limit" in status
    assert "no text was cut off" in status
    assert pages == []
    assert not path.exists()


def test_damaged_pdf_has_friendly_error_and_deletes_upload(tmp_path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"not a PDF")

    text, status, pages = ui.extract_upload(str(path))

    assert text == ""
    assert "damaged or unreadable" in status
    assert pages == []
    assert not path.exists()


def test_unsupported_upload_type_is_reported_and_deleted(tmp_path):
    path = tmp_path / "source.bin"
    path.write_bytes(b"file")

    text, status, pages = ui.extract_upload(str(path))

    assert text == ""
    assert "Unsupported file type" in status
    assert pages == []
    assert not path.exists()


def test_upload_over_10_mb_is_rejected_and_deleted(tmp_path):
    path = tmp_path / "too-large.txt"
    path.write_bytes(b"x" * (ui.MAX_UPLOAD_BYTES + 1))

    text, status, pages = ui.extract_upload(str(path))

    assert text == ""
    assert "10 MB or smaller" in status
    assert pages == []
    assert not path.exists()


def test_pdf_page_range_returns_full_selected_text():
    pages = ["A" * 400, "B" * 400]

    text, status, remaining_pages, panel = ui.choose_pdf_range(pages, 1, 2)

    assert text == "\n".join(pages)
    assert "Pages 1-2: 801 characters" in status
    assert remaining_pages == []
    assert panel["visible"] is False


def test_oversized_pdf_range_is_not_silently_truncated():
    pages = ["x" * ui.MAX_SOURCE_CHARS, "extra"]

    text, status, remaining_pages, panel = ui.choose_pdf_range(pages, 1, 2)

    assert text["__type__"] == "update"
    assert "still contain" in status
    assert remaining_pages == pages
    assert panel["visible"] is True
