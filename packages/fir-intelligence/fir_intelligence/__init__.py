from .models import ExtractedDocument, ExtractedPage
from .pdf_extractor import extract_pdf

from .ocr import (
    extract_image_text,
    extract_page_ocr,
    get_available_languages
)

from .pipeline import process_fir

from .normalizer import (
    normalize_text,
    detect_language,
    split_sentences
)

from .classifier import (
    ClassificationResult,
    classify_fir
)

from .accident_models import (
    AccidentRecord,
    ExtractedField,
    SourceEvidence
)

from .extractor import extract_accident_record

from .evidence import (
    find_evidence,
    evidence_exists
)


__all__ = [
    "ExtractedDocument",
    "ExtractedPage",
    "extract_pdf",
    "extract_image_text",
    "extract_page_ocr",
    "get_available_languages",
    "process_fir",
    "normalize_text",
    "detect_language",
    "split_sentences",
    "ClassificationResult",
    "classify_fir",
    "AccidentRecord",
    "ExtractedField",
    "SourceEvidence",
    "extract_accident_record",
    "find_evidence",
    "evidence_exists"
]