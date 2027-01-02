import json

import pymupdf
import pytest

from fir_intelligence.service import analyze_fir


def create_pdf(tmp_path, text):

    path = tmp_path / "synthetic.pdf"

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (50, 50),
            text,
            fontsize=12
        )

        document.save(str(path))

    return path


@pytest.fixture
def accident_pdf(tmp_path):

    return create_pdf(
        tmp_path,
        "Synthetic road accident report.\n"
        "FIR Number: 301/2026\n"
        "Accident Date: 15/12/2026\n"
        "Accident Location: Example Road\n"
        "Vehicles Involved: Car and Bus\n"
        "Injuries: 1"
    )


def test_service_classification(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.classification.category == (
        "road_accident"
    )


def test_service_fir_number(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.accident_record.fir_number.value == (
        "301/2026"
    )


def test_service_location(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.accident_record.accident_location.value == (
        "Example Road"
    )


def test_service_requires_review(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.requires_human_review is True

    assert result.status == "review_required"


def test_service_pending_verification(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.accident_record.verification_status == (
        "pending"
    )


def test_service_metadata(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.metadata.total_pages == 1

    assert result.metadata.total_fields == 13

    assert result.metadata.extracted_fields == 5


def test_service_offline_mode(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.metadata.extraction_mode == (
        "offline"
    )


def test_service_evidence(accident_pdf):

    result = analyze_fir(accident_pdf)

    evidence = (
        result.accident_record.fir_number.evidence
    )

    assert evidence

    assert evidence[0].page_number == 1


def test_service_json_serialization(accident_pdf):

    result = analyze_fir(accident_pdf)

    data = json.loads(
        result.model_dump_json()
    )

    assert data["filename"] == "synthetic.pdf"

    assert data["requires_human_review"] is True


def test_service_non_accident(tmp_path):

    path = create_pdf(
        tmp_path,
        "Synthetic police complaint regarding "
        "mobile phone theft."
    )

    result = analyze_fir(path)

    assert result.status == "non_accident"


def test_service_uncertain(tmp_path):

    path = create_pdf(
        tmp_path,
        "Synthetic complaint with insufficient "
        "information about the incident."
    )

    result = analyze_fir(path)

    assert result.status == "uncertain"


def test_service_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):

        analyze_fir(
            tmp_path / "missing.pdf"
        )


def test_service_completeness(accident_pdf):

    result = analyze_fir(accident_pdf)

    assert result.metadata.extraction_completeness == (
        38.46
    )