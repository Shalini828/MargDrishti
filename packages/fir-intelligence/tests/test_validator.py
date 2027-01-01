from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.validator import (
    validate_value,
    validate_source,
    value_has_text_support
)


def make_document():
    return ExtractedDocument(
        filename="synthetic.pdf",
        total_pages=1,
        pages=[
            ExtractedPage(
                page_number=1,
                text="Accident occurred on Example Road."
            )
        ]
    )


def test_valid_date():
    assert validate_value(
        "accident_date", "2026-12-15"
    )


def test_invalid_date():
    assert not validate_value(
        "accident_date", "2026-15-32"
    )


def test_valid_time():
    assert validate_value(
        "accident_time", "14:30"
    )


def test_invalid_time():
    assert not validate_value(
        "accident_time", "28:70"
    )


def test_valid_age():
    assert validate_value("victim_age", 32)


def test_invalid_age():
    assert not validate_value("victim_age", 150)


def test_negative_count():
    assert not validate_value("injuries", -1)


def test_boolean_count():
    assert not validate_value("injuries", True)


def test_valid_list():
    assert validate_value(
        "vehicle_types", ["car", "truck"]
    )


def test_valid_source():
    assert validate_source(
        make_document(),
        1,
        "Accident occurred on Example Road."
    ) is not None


def test_invented_source():
    assert validate_source(
        make_document(),
        1,
        "Invented location"
    ) is None


def test_wrong_page():
    assert validate_source(
        make_document(),
        2,
        "Accident occurred on Example Road."
    ) is None


def test_supported_value():
    assert value_has_text_support(
        "Example Road",
        "Accident occurred on Example Road."
    )


def test_unsupported_value():
    assert not value_has_text_support(
        "Mumbai",
        "Accident occurred on Example Road."
    )