from pathlib import Path

import pymupdf

from .models import ExtractedDocument, ExtractedPage


MAX_FILE_SIZE = 20 * 1024 * 1024
MAX_PAGES = 100


def extract_pdf(
    file_path: str | Path,
    min_text_length: int = 30
) -> ExtractedDocument:

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("PDF file not found.")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    if path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 20 MB limit.")

    if min_text_length < 1:
        raise ValueError("Invalid text length threshold.")

    pages = []
    warnings = []

    try:
        pdf_bytes = path.read_bytes()

        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf",
        )

    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise ValueError(
            "Invalid or corrupted PDF document."
        ) from exc

    with document:

        if not document.is_pdf:
            raise ValueError("Invalid PDF document.")

        if document.needs_pass:
            raise ValueError("Password-protected PDF.")

        if len(document) == 0:
            raise ValueError("PDF contains no pages.")

        if len(document) > MAX_PAGES:
            raise ValueError("PDF exceeds the page limit.")

        for index, page in enumerate(document):

            text = page.get_text(
                "text", sort=True
            ).strip()

            meaningful_length = len(
                "".join(text.split())
            )

            needs_ocr = meaningful_length < min_text_length

            if needs_ocr:
                warnings.append(
                    f"Page {index + 1} may require OCR."
                )

            pages.append(
                ExtractedPage(
                    page_number=index + 1,
                    text=text,
                    needs_ocr=needs_ocr,
                    extraction_method=(
                        "ocr_pending" if needs_ocr else "digital"
                    )
                )
            )

    return ExtractedDocument(
        filename=path.name,
        total_pages=len(pages),
        pages=pages,
        warnings=warnings
    )