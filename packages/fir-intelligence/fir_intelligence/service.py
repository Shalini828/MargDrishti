from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .pipeline import process_fir
from .classifier import classify_fir, ClassificationResult
from .hybrid_extractor import hybrid_extract
from .accident_models import AccidentRecord
from .llm_client import LLMClient
from .prompts import EXTRACTION_FIELDS


class ProcessingMetadata(BaseModel):

    total_pages: int

    ocr_processed_pages: list[int] = Field(
        default_factory=list
    )

    pending_ocr_pages: list[int] = Field(
        default_factory=list
    )

    average_ocr_confidence: float | None = None

    extracted_fields: int = 0

    total_fields: int = 0

    extraction_completeness: float = 0.0

    extraction_mode: Literal[
        "offline", "hybrid"
    ] = "offline"


class FIRProcessingResult(BaseModel):

    filename: str

    status: Literal[
        "review_required",
        "non_accident",
        "uncertain",
        "incomplete"
    ]

    classification: ClassificationResult

    accident_record: AccidentRecord

    metadata: ProcessingMetadata

    warnings: list[str] = Field(
        default_factory=list
    )

    requires_human_review: bool = True


def analyze_fir(
    file_path: str | Path,
    language: str = "eng+hin",
    client: LLMClient | None = None
) -> FIRProcessingResult:

    document = process_fir(
        file_path,
        language=language
    )

    classification = classify_fir(
        document.full_text
    )

    record = hybrid_extract(
        document,
        client
    )

    extracted_fields = sum(
        getattr(record, name).value is not None
        for name in EXTRACTION_FIELDS
    )

    total_fields = len(EXTRACTION_FIELDS)

    completeness = round(
        extracted_fields / total_fields * 100,
        2
    )

    warnings = list(dict.fromkeys(
        document.warnings + record.warnings
    ))

    if document.requires_ocr:

        status = "incomplete"

        warnings.append(
            "Some pages could not be processed."
        )

    elif classification.category == "non_accident":

        status = "non_accident"

    elif classification.category == "uncertain":

        status = "uncertain"

    else:

        status = "review_required"

    metadata = ProcessingMetadata(
        total_pages=document.total_pages,
        ocr_processed_pages=(
            document.ocr_processed_pages
        ),
        pending_ocr_pages=document.scanned_pages,
        average_ocr_confidence=(
            document.average_ocr_confidence
        ),
        extracted_fields=extracted_fields,
        total_fields=total_fields,
        extraction_completeness=completeness,
        extraction_mode=(
            "hybrid" if client is not None
            else "offline"
        )
    )

    return FIRProcessingResult(
        filename=document.filename,
        status=status,
        classification=classification,
        accident_record=record,
        metadata=metadata,
        warnings=warnings,
        requires_human_review=True
    )