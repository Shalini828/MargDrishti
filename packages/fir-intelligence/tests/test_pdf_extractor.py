import pymupdf
import pytest

from fir_intelligence import extract_pdf


def test_extract_digital_pdf(tmp_path):

    path = tmp_path / "sample_fir.pdf"

    with pymupdf.open() as doc:
        page = doc.new_page()

        page.insert_text(
            (50, 50),
            "Synthetic FIR: A road accident was reported."
        )

        doc.save(path)

    result = extract_pdf(path)

    assert result.total_pages == 1
    assert "road accident" in result.full_text
    assert result.requires_ocr is False
    assert result.pages[0].extraction_method == "digital"


def test_empty_page_requires_ocr(tmp_path):

    path = tmp_path / "scanned_fir.pdf"

    with pymupdf.open() as doc:
        doc.new_page()
        doc.save(path)

    result = extract_pdf(path)

    assert result.requires_ocr is True
    assert result.scanned_pages == [1]
    assert len(result.warnings) == 1


def test_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):
        extract_pdf(tmp_path / "missing.pdf")


def test_invalid_extension(tmp_path):

    path = tmp_path / "sample.txt"
    path.write_text("Sample text")

    with pytest.raises(ValueError):
        extract_pdf(path)


def test_multiple_pages(tmp_path):

    path = tmp_path / "multiple_pages.pdf"

    with pymupdf.open() as doc:

        for index in range(3):
            page = doc.new_page()

            page.insert_text(
                (50, 50),
                f"Synthetic accident report page {index + 1}"
            )

        doc.save(path)

    result = extract_pdf(path)

    assert result.total_pages == 3
    assert result.pages[0].page_number == 1
    assert result.pages[2].page_number == 3


def test_corrupted_pdf(tmp_path):

    path = tmp_path / "corrupted.pdf"
    path.write_bytes(b"Invalid PDF content")

    with pytest.raises(ValueError):
        extract_pdf(path)


def test_mixed_document(tmp_path):

    path = tmp_path / "mixed_fir.pdf"

    with pymupdf.open() as doc:

        page = doc.new_page()

        page.insert_text(
            (50, 50),
            "Synthetic FIR containing road accident information."
        )

        doc.new_page()
        doc.save(path)

    result = extract_pdf(path)

    assert result.total_pages == 2
    assert result.pages[0].needs_ocr is False
    assert result.pages[1].needs_ocr is True
    assert result.scanned_pages == [2]


def test_password_protected_pdf(tmp_path):

    path = tmp_path / "protected.pdf"

    with pymupdf.open() as doc:
        doc.new_page()

        doc.save(
            path,
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw="owner123",
            user_pw="test123"
        )

    with pytest.raises(ValueError, match="Password"):
        extract_pdf(path)