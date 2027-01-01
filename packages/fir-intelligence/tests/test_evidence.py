from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.accident_models import (
    SourceEvidence
)

from fir_intelligence.evidence import (
    find_evidence,
    evidence_exists,
    determine_confidence
)


def sample_document():

    return ExtractedDocument(
        filename="synthetic.pdf",
        total_pages=2,
        pages=[
            ExtractedPage(
                page_number=1,
                text="FIR Number: 123/2026"
            ),
            ExtractedPage(
                page_number=2,
                text="Accident Location: Example Road"
            )
        ]
    )


def test_find_evidence():

    result = find_evidence(
        sample_document(),
        "123/2026"
    )

    assert len(result) == 1
    assert result[0].page_number == 1


def test_second_page_evidence():

    result = find_evidence(
        sample_document(),
        "Example Road"
    )

    assert result[0].page_number == 2


def test_missing_evidence():

    result = find_evidence(
        sample_document(),
        "Unknown Location"
    )

    assert result == []


def test_validate_evidence():

    evidence = SourceEvidence(
        page_number=1,
        source_text="FIR Number: 123/2026"
    )

    assert evidence_exists(
        sample_document(),
        evidence
    )


def test_reject_invented_evidence():

    evidence = SourceEvidence(
        page_number=1,
        source_text="Invented information"
    )

    assert not evidence_exists(
        sample_document(),
        evidence
    )


def test_confidence():

    evidence = find_evidence(
        sample_document(),
        "123/2026"
    )

    assert determine_confidence(
        evidence
    ) == "high"


def test_unknown_confidence():

    assert determine_confidence(
        []
    ) == "unknown"