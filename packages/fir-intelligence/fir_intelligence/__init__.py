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
from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.hybrid_extractor import (
    hybrid_extract
)


class MockClient:

    def generate(self, prompt):

        return {
            "accident_location": {
                "value": "Example Road",
                "page_number": 1,
                "source_text": (
                    "A road accident occurred "
                    "on Example Road."
                )
            }
        }


def make_document(text):

    return ExtractedDocument(
        filename="synthetic.pdf",
        total_pages=1,
        pages=[
            ExtractedPage(
                page_number=1,
                text=text
            )
        ]
    )


def test_rule_only_extraction():

    document = make_document(
        "Road accident reported.\n"
        "FIR Number: 123/2026"
    )

    result = hybrid_extract(document)

    assert result.fir_number.value == "123/2026"


def test_hybrid_extraction():

    document = make_document(
        "FIR Number: 123/2026\n"
        "A road accident occurred on Example Road."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.fir_number.value == "123/2026"

    assert result.accident_location.value == (
        "Example Road"
    )


def test_non_accident_filter():

    document = make_document(
        "A mobile phone theft was reported."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.accident_location.value is None


def test_conflicting_values():

    document = make_document(
        "Accident Location: Sample Street\n"
        "A road accident occurred on Example Road."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.accident_location.value == (
        "Sample Street"
    )

    assert result.accident_location.confidence == "low"

    assert any(
        "Conflicting extraction" in warning
        for warning in result.warnings
    )

from .gemini_client import GeminiLLMClient

__all__ += [
    "GeminiLLMClient"
]

from .verification import (
    VerificationChange,
    VerificationResult,
    review_field,
    get_unverified_fields,
    approve_record,
    reject_record
)

from .service import (
    analyze_fir,
    FIRProcessingResult,
    ProcessingMetadata

)
__all__ += [
    "VerificationChange",
    "VerificationResult",
    "review_field",
    "get_unverified_fields",
    "approve_record",
    "reject_record"
]
