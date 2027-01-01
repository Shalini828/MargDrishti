from .models import ExtractedDocument
from .accident_models import SourceEvidence
from .normalizer import normalize_text


def find_evidence(
    document: ExtractedDocument,
    query: str
) -> list[SourceEvidence]:

    normalized_query = normalize_text(query).casefold()

    if not normalized_query:
        return []

    evidence = []

    for page in document.pages:

        for line in page.text.splitlines():

            normalized_line = normalize_text(
                line
            ).casefold()

            if normalized_query in normalized_line:

                evidence.append(
                    SourceEvidence(
                        page_number=page.page_number,
                        source_text=line.strip(),
                        extraction_method=(
                            page.extraction_method
                        )
                    )
                )

    return evidence


def evidence_exists(
    document: ExtractedDocument,
    evidence: SourceEvidence
) -> bool:

    for page in document.pages:

        if page.page_number != evidence.page_number:
            continue

        if evidence.source_text in page.text:
            return True

    return False


def determine_confidence(
    evidence: list[SourceEvidence]
) -> str:

    if not evidence:
        return "unknown"

    if all(
        item.extraction_method == "digital"
        for item in evidence
    ):
        return "high"

    return "medium"