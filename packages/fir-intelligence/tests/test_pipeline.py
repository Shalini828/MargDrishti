import pymupdf

from fir_intelligence import process_fir


def test_digital_pipeline(tmp_path):

    path = tmp_path / "digital.pdf"

    with pymupdf.open() as doc:

        page = doc.new_page()

        page.insert_text(
            (50, 100),
            "Synthetic FIR containing road accident details."
        )

        doc.save(path)

    result = process_fir(path)

    assert result.requires_ocr is False
    assert result.pages[0].extraction_method == "digital"
    assert "accident" in result.full_text


def test_scanned_pipeline(tmp_path):

    path = tmp_path / "scanned.pdf"

    with pymupdf.open() as source:

        page = source.new_page()

        page.insert_text(
            (50, 100),
            "Synthetic road accident report",
            fontsize=22
        )

        pixmap = page.get_pixmap(dpi=300)
        image_bytes = pixmap.tobytes("png")

        with pymupdf.open() as scanned:

            scanned_page = scanned.new_page()

            scanned_page.insert_image(
                scanned_page.rect,
                stream=image_bytes
            )

            scanned.save(
                path,
                garbage=4,
                deflate=True
            )

    result = process_fir(path)

    assert result.requires_ocr is False
    assert result.pages[0].extraction_method == "ocr"
    assert "accident" in result.full_text.lower()
    assert result.pages[0].ocr_confidence is not None


def test_blank_document(tmp_path):

    path = tmp_path / "blank.pdf"

    with pymupdf.open() as doc:
        doc.new_page()
        doc.save(path)

    result = process_fir(path)

    assert result.requires_ocr is True
    assert len(result.warnings) > 0


def test_missing_ocr_language(tmp_path):

    path = tmp_path / "blank.pdf"

    with pymupdf.open() as doc:
        doc.new_page()
        doc.save(path)

    result = process_fir(
        path,
        language="invalid_language"
    )

    assert result.requires_ocr is True

    assert any(
        "Missing OCR languages" in warning
        for warning in result.warnings
    )