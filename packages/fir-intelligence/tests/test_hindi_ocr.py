import pytest

from evaluation.generate_hindi_sample import (
    generate_hindi_sample,
    FONT_PATH
)

from fir_intelligence import (
    extract_pdf,
    process_fir,
    get_available_languages,
    extract_accident_record,
    classify_fir
)


@pytest.fixture(scope="module")
def hindi_pdf(tmp_path_factory):

    if not FONT_PATH.exists():
        pytest.skip("Hindi font unavailable.")

    if "hin" not in get_available_languages():
        pytest.skip("Hindi OCR unavailable.")

    path = (
        tmp_path_factory.mktemp("hindi_ocr")
        / "synthetic_hindi.pdf"
    )

    return generate_hindi_sample(path)


@pytest.fixture(scope="module")
def processed_document(hindi_pdf):

    return process_fir(
        hindi_pdf,
        language="hin"
    )


def test_scanned_pdf_detection(hindi_pdf):

    document = extract_pdf(hindi_pdf)

    assert document.requires_ocr is True
    assert document.total_pages == 1


def test_hindi_ocr_processing(processed_document):

    assert processed_document.requires_ocr is False

    assert processed_document.ocr_processed_pages == [1]


def test_hindi_text_recognition(processed_document):

    text = processed_document.full_text

    assert "सड़क" in text
    assert "दुर्घटना" in text


def test_hindi_ocr_confidence(processed_document):

    confidence = (
        processed_document.average_ocr_confidence
    )

    assert confidence is not None
    assert 0 <= confidence <= 100


def test_hindi_accident_classification(
    processed_document
):

    result = classify_fir(
        processed_document.full_text
    )

    assert result.category == "road_accident"


def test_hindi_location_extraction(
    processed_document
):

    result = extract_accident_record(
        processed_document
    )

    assert result.accident_location.value == (
        "उदाहरण मार्ग"
    )


def test_hindi_ocr_evidence(processed_document):

    result = extract_accident_record(
        processed_document
    )

    assert result.accident_location.evidence

    evidence = result.accident_location.evidence[0]

    assert evidence.page_number == 1
    assert evidence.extraction_method == "ocr"