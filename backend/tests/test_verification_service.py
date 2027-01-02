from uuid import uuid4

import pymupdf
import pytest

from sqlalchemy.orm import Session

from backend.app.db.session import engine

from backend.app.services.fir_service import (
    process_and_store_fir,
    EXTRACTION_FIELDS,
)

from backend.app.services.verification_service import (
    get_accident_for_review,
    restore_extracted_record,
    verify_accident_field,
    approve_accident,
    reject_accident,
    get_verification_status,
    get_verification_history,
)


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def fir(db, tmp_path):
    path = tmp_path / "verification_test.pdf"

    content = (
        "SYNTHETIC ROAD ACCIDENT FIR\n"
        "FIR Number: 801/2027\n"
        "Accident Date: 01/01/2027\n"
        "Accident Location: Example Road\n"
        "Vehicles Involved: Car and Bus\n"
        "Number of Injured: 1\n"
        "A road accident occurred at Example Road.\n"
        f"Test reference: {uuid4().hex}"
    )

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((50, 50), content, fontsize=11)
        document.save(str(path))

    return process_and_store_fir(db, path)


def test_initial_verification_status(db, fir):
    status = get_verification_status(db, fir.id)

    assert status["verification_status"] == "pending"
    assert status["total_fields"] == 13
    assert status["verified_fields"] == 0
    assert status["verification_completeness"] == 0


def test_restore_extracted_record(db, fir):
    accident = get_accident_for_review(db, fir.id)
    record = restore_extracted_record(accident)

    assert record.fir_number.value == "801/2027"
    assert record.verification_status == "pending"


def test_confirm_field(db, fir):
    accident = verify_accident_field(
        db,
        fir.id,
        field_name="fir_number",
        value="801/2027",
        reviewer_id="demo-reviewer",
        reason="Confirmed from synthetic FIR",
    )

    assert accident.fir_number == "801/2027"

    record = restore_extracted_record(accident)

    assert record.fir_number.verified is True


def test_correct_field(db, fir):
    accident = verify_accident_field(
        db,
        fir.id,
        field_name="accident_location",
        value="Corrected Example Road",
        reviewer_id="demo-reviewer",
        reason="Location correction",
    )

    assert accident.accident_location == (
        "Corrected Example Road"
    )

    record = restore_extracted_record(accident)

    assert record.accident_location.verified is True


def test_clear_field(db, fir):
    accident = verify_accident_field(
        db,
        fir.id,
        field_name="injuries",
        value=None,
        reviewer_id="demo-reviewer",
        reason="Value could not be confirmed",
    )

    assert accident.injuries is None


def test_verification_progress(db, fir):
    verify_accident_field(
        db,
        fir.id,
        field_name="fir_number",
        value="801/2027",
        reviewer_id="demo-reviewer",
        reason="Confirmed",
    )

    status = get_verification_status(db, fir.id)

    assert status["verified_fields"] == 1
    assert len(status["unverified_fields"]) == 12


def test_confirmation_history(db, fir):
    verify_accident_field(
        db,
        fir.id,
        field_name="fir_number",
        value="801/2027",
        reviewer_id="demo-reviewer",
        reason="Confirmed",
    )

    history = get_verification_history(db, fir.id)

    assert len(history) == 1
    assert history[0].action == "confirmed"
    assert history[0].field_name == "fir_number"


def test_correction_history(db, fir):
    verify_accident_field(
        db,
        fir.id,
        field_name="accident_location",
        value="Corrected Example Road",
        reviewer_id="demo-reviewer",
        reason="Location correction",
    )

    history = get_verification_history(db, fir.id)

    assert history[0].action == "corrected"
    assert history[0].previous_value == "Example Road"
    assert history[0].corrected_value == (
        "Corrected Example Road"
    )


def test_invalid_field(db, fir):
    with pytest.raises(ValueError):
        verify_accident_field(
            db,
            fir.id,
            field_name="invalid_field",
            value="test",
            reviewer_id="demo-reviewer",
            reason="Invalid field test",
        )


def test_invalid_value(db, fir):
    with pytest.raises(ValueError):
        verify_accident_field(
            db,
            fir.id,
            field_name="injuries",
            value=-1,
            reviewer_id="demo-reviewer",
            reason="Invalid value test",
        )


def test_empty_reviewer(db, fir):
    with pytest.raises(ValueError):
        verify_accident_field(
            db,
            fir.id,
            field_name="fir_number",
            value="801/2027",
            reviewer_id="",
            reason="Reviewer validation",
        )


def test_empty_reason(db, fir):
    with pytest.raises(ValueError):
        verify_accident_field(
            db,
            fir.id,
            field_name="fir_number",
            value="801/2027",
            reviewer_id="demo-reviewer",
            reason="",
        )


def test_premature_approval(db, fir):
    with pytest.raises(ValueError):
        approve_accident(
            db,
            fir.id,
            reviewer_id="demo-reviewer",
            reason="Attempted early approval",
        )


def test_approve_after_full_review(db, fir):
    accident = get_accident_for_review(db, fir.id)
    record = restore_extracted_record(accident)

    for field_name in EXTRACTION_FIELDS:
        value = getattr(record, field_name).value

        verify_accident_field(
            db,
            fir.id,
            field_name=field_name,
            value=value,
            reviewer_id="demo-reviewer",
            reason="Synthetic field reviewed",
        )

    approved = approve_accident(
        db,
        fir.id,
        reviewer_id="demo-reviewer",
        reason="All fields reviewed",
    )

    assert approved.verification_status == "verified"

    status = get_verification_status(db, fir.id)

    assert status["verified_fields"] == 13
    assert status["verification_completeness"] == 100


def test_reject_record(db, fir):
    accident = reject_accident(
        db,
        fir.id,
        reviewer_id="demo-reviewer",
        reason="Synthetic rejection test",
    )

    assert accident.verification_status == "rejected"


def test_rejection_history(db, fir):
    reject_accident(
        db,
        fir.id,
        reviewer_id="demo-reviewer",
        reason="Synthetic rejection test",
    )

    history = get_verification_history(db, fir.id)

    assert history[0].action == "rejected"
    assert history[0].corrected_value == "rejected"


def test_cannot_edit_rejected_record(db, fir):
    reject_accident(
        db,
        fir.id,
        reviewer_id="demo-reviewer",
        reason="Synthetic rejection test",
    )

    with pytest.raises(ValueError):
        verify_accident_field(
            db,
            fir.id,
            field_name="fir_number",
            value="802/2027",
            reviewer_id="demo-reviewer",
            reason="Attempted modification",
        )


def test_missing_accident(db):
    with pytest.raises(LookupError):
        get_accident_for_review(db, uuid4())