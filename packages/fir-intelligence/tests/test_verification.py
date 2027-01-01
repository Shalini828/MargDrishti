import pytest

from fir_intelligence.accident_models import (
    AccidentRecord,
    SourceEvidence
)

from fir_intelligence.prompts import (
    EXTRACTION_FIELDS
)

from fir_intelligence.verification import (
    review_field,
    get_unverified_fields,
    approve_record,
    reject_record
)


def make_record():

    record = AccidentRecord(
        filename="synthetic.pdf"
    )

    record.fir_number.value = "123/2026"

    record.accident_location.value = (
        "Example Road"
    )

    record.accident_date.value = "2026-12-15"

    return record


def test_confirm_field():

    result = review_field(
        make_record(),
        "fir_number",
        "123/2026",
        "reviewer-001",
        "Confirmed from source"
    )

    assert result.record.fir_number.verified
    assert result.changes[0].action == "confirmed"


def test_correct_field():

    result = review_field(
        make_record(),
        "accident_location",
        "Sample Street",
        "reviewer-001",
        "Corrected location"
    )

    assert result.record.accident_location.value == (
        "Sample Street"
    )

    assert result.changes[0].previous_value == (
        "Example Road"
    )

    assert result.changes[0].action == "corrected"


def test_original_record_preserved():

    record = make_record()

    review_field(
        record,
        "accident_location",
        "Sample Street",
        "reviewer-001",
        "Correction"
    )

    assert record.accident_location.value == (
        "Example Road"
    )


def test_clear_field():

    result = review_field(
        make_record(),
        "accident_location",
        None,
        "reviewer-001",
        "Information unavailable"
    )

    assert result.record.accident_location.value is None
    assert result.changes[0].action == "cleared"


def test_invalid_field():

    with pytest.raises(ValueError):

        review_field(
            make_record(),
            "unknown_field",
            "test",
            "reviewer-001",
            "Test"
        )


def test_invalid_date():

    with pytest.raises(ValueError):

        review_field(
            make_record(),
            "accident_date",
            "invalid-date",
            "reviewer-001",
            "Test"
        )


def test_missing_reviewer():

    with pytest.raises(ValueError):

        review_field(
            make_record(),
            "fir_number",
            "123/2026",
            "",
            "Test"
        )


def test_missing_reason():

    with pytest.raises(ValueError):

        review_field(
            make_record(),
            "fir_number",
            "123/2026",
            "reviewer-001",
            ""
        )


def test_unverified_fields():

    fields = get_unverified_fields(
        make_record()
    )

    assert "fir_number" in fields
    assert "accident_location" in fields


def test_block_unverified_approval():

    with pytest.raises(ValueError):

        approve_record(make_record())


def test_approve_verified_record():

    record = make_record()

    for name in EXTRACTION_FIELDS:

        result = review_field(
            record,
            name,
            getattr(record, name).value,
            "reviewer-001",
            "Reviewed synthetic document"
        )

        record = result.record

    approved = approve_record(record)

    assert approved.verification_status == "verified"


def test_reject_record():

    rejected = reject_record(
        make_record()
    )

    assert rejected.verification_status == "rejected"


def test_block_rejected_record_edit():

    record = reject_record(
        make_record()
    )

    with pytest.raises(ValueError):

        review_field(
            record,
            "fir_number",
            "456/2026",
            "reviewer-001",
            "Correction"
        )


def test_remove_outdated_evidence():

    record = make_record()

    record.accident_location.evidence = [
        SourceEvidence(
            page_number=1,
            source_text="Example Road"
        )
    ]

    result = review_field(
        record,
        "accident_location",
        "Sample Street",
        "reviewer-001",
        "Corrected after review"
    )

    assert result.record.accident_location.evidence == []


def test_missing_required_fields():

    record = AccidentRecord(
        filename="synthetic.pdf"
    )

    for name in EXTRACTION_FIELDS:
        getattr(record, name).verified = True

    with pytest.raises(ValueError):
        approve_record(record)