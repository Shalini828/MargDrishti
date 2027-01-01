from pathlib import Path

import pymupdf

from .models import ExtractedDocument
from .pdf_extractor import extract_pdf
from .ocr import (
    extract_page_ocr,
    get_available_languages
)


def process_fir(
    file_path: str | Path,
    language: str = "eng+hin",
    min_text_length: int = 30
) -> ExtractedDocument:

    result = extract_pdf(
        file_path,
        min_text_length=min_text_length
    )

    if not result.requires_ocr:
        return result

    try:
        available_languages = get_available_languages()

    except Exception:
        result.warnings.append(
            "OCR engine is unavailable."
        )
        return result

    required_languages = language.split("+")

    missing_languages = [
        lang
        for lang in required_languages
        if lang not in available_languages
    ]

    if missing_languages:
        result.warnings.append(
            "Missing OCR languages: "
            + ", ".join(missing_languages)
        )

        return result

    with pymupdf.open(file_path) as document:

        for extracted_page in result.pages:

            if not extracted_page.needs_ocr:
                continue

            page_number = extracted_page.page_number

            try:
                page = document[page_number - 1]

                text, confidence = extract_page_ocr(
                    page,
                    language=language
                )

                if not text.strip():
                    result.warnings.append(
                        f"OCR returned no text on page "
                        f"{page_number}."
                    )
                    continue

                extracted_page.text = text
                extracted_page.needs_ocr = False
                extracted_page.extraction_method = "ocr"
                extracted_page.ocr_confidence = confidence

                pending_warning = (
                    f"Page {page_number} may require OCR."
                )

                if pending_warning in result.warnings:
                    result.warnings.remove(pending_warning)

                if confidence is not None and confidence < 60:
                    result.warnings.append(
                        f"Low OCR confidence on page "
                        f"{page_number}. Manual review required."
                    )

            except Exception:
                result.warnings.append(
                    f"OCR processing failed on page "
                    f"{page_number}."
                )

    return result