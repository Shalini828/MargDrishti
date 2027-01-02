from copy import deepcopy
from datetime import date, time
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from fir_intelligence.accident_models import (
    AccidentRecord as ExtractedAccidentRecord,
)

from fir_intelligence.verification import (
    review_field,
    approve_record,
    reject_record,
    get_unverified_fields,
)

from backend.app.models import (
    AccidentRecord,
    FieldEvidence,
    VerificationHistory,
)

from backend.app.services.fir_service import (
    EXTRACTION_FIELDS,
)


def get_accident_for_review(
    db: Session,
    fir_id: UUID,
    lock: bool = False,
) -> AccidentRecord:

    statement = select(AccidentRecord).where(
        AccidentRecord.fir_id == fir_id
    )

    if lock:
        statement = statement.with_for_update()

    accident = db.execute(
        statement
    ).scalar_one_or_none()

    if accident is None:
        raise LookupError("Accident record not found")

    return accident


def restore_extracted_record(
    accident: AccidentRecord,
) -> ExtractedAccidentRecord:

    payload = deepcopy(accident.extraction_payload)

    payload["verification_status"] = (
        accident.verification_status
    )

    return ExtractedAccidentRecord.model_validate(
        payload
    )


def update_database_record(
    accident: AccidentRecord,
    record: ExtractedAccidentRecord,
) -> None:

    for field_name in EXTRACTION_FIELDS:
        field = getattr(record, field_name)
        value = field.value

        if field_name == "accident_date" and value is not None:
            value = date.fromisoformat(value)

        if field_name == "accident_time" and value is not None:
            value = time.fromisoformat(value)

        setattr(
            accident,
            field_name,
            value,
        )

    accident.verification_status = (
        record.verification_status
    )

    accident.extraction_payload = record.model_dump(
        mode="json"
    )


def add_verification_history(
    db: Session,
    accident_id: UUID,
    action: str,
    reviewer_id: str,
    reason: str,
    field_name: str | None = None,
    previous_value=None,
    corrected_value=None,
) -> VerificationHistory:

    history = VerificationHistory(
        accident_id=accident_id,
        field_name=field_name,
        previous_value=previous_value,
        corrected_value=corrected_value,
        action=action,
        reviewer_id=reviewer_id,
        reason=reason,
    )

    db.add(history)

    return history


def verify_accident_field(
    db: Session,
    fir_id: UUID,
    field_name: str,
    value,
    reviewer_id: str,
    reason: str,
) -> AccidentRecord:

    accident = get_accident_for_review(
        db,
        fir_id,
        lock=True,
    )

    record = restore_extracted_record(accident)

    result = review_field(
        record,
        field_name=field_name,
        value=value,
        reviewer_id=reviewer_id,
        reason=reason,
    )

    update_database_record(
        accident,
        result.record,
    )

    for change in result.changes:
        add_verification_history(
            db,
            accident_id=accident.id,
            field_name=change.field_name,
            previous_value=change.previous_value,
            corrected_value=change.corrected_value,
            action=change.action,
            reviewer_id=change.reviewer_id,
            reason=change.reason,
        )

        statement = select(FieldEvidence).where(
            FieldEvidence.accident_id == accident.id,
            FieldEvidence.field_name == change.field_name,
        )

        evidence_records = db.scalars(
            statement
        ).all()

        for evidence in evidence_records:
            evidence.verified = (
                change.action == "confirmed"
            )

    db.flush()

    return accident


def approve_accident(
    db: Session,
    fir_id: UUID,
    reviewer_id: str,
    reason: str,
) -> AccidentRecord:

    if not reviewer_id.strip() or not reason.strip():
        raise ValueError(
            "Reviewer and reason are required"
        )

    accident = get_accident_for_review(
        db,
        fir_id,
        lock=True,
    )

    record = restore_extracted_record(accident)

    approved = approve_record(record)

    previous_status = accident.verification_status

    update_database_record(
        accident,
        approved,
    )

    add_verification_history(
        db,
        accident_id=accident.id,
        action="approved",
        reviewer_id=reviewer_id,
        reason=reason,
        previous_value=previous_status,
        corrected_value="verified",
    )

    db.flush()

    return accident


def reject_accident(
    db: Session,
    fir_id: UUID,
    reviewer_id: str,
    reason: str,
) -> AccidentRecord:

    if not reviewer_id.strip() or not reason.strip():
        raise ValueError(
            "Reviewer and reason are required"
        )

    accident = get_accident_for_review(
        db,
        fir_id,
        lock=True,
    )

    record = restore_extracted_record(accident)

    rejected = reject_record(record)

    previous_status = accident.verification_status

    update_database_record(
        accident,
        rejected,
    )

    add_verification_history(
        db,
        accident_id=accident.id,
        action="rejected",
        reviewer_id=reviewer_id,
        reason=reason,
        previous_value=previous_status,
        corrected_value="rejected",
    )

    db.flush()

    return accident


def get_verification_status(
    db: Session,
    fir_id: UUID,
) -> dict:

    accident = get_accident_for_review(
        db,
        fir_id,
    )

    record = restore_extracted_record(accident)

    unverified = get_unverified_fields(record)

    total = len(EXTRACTION_FIELDS)

    verified = total - len(unverified)

    return {
        "fir_id": fir_id,
        "accident_id": accident.id,
        "verification_status": (
            accident.verification_status
        ),
        "total_fields": total,
        "verified_fields": verified,
        "unverified_fields": unverified,
        "verification_completeness": round(
            verified / total * 100,
            2,
        ),
    }


def get_verification_history(
    db: Session,
    fir_id: UUID,
) -> list[VerificationHistory]:

    accident = get_accident_for_review(
        db,
        fir_id,
    )

    statement = (
        select(VerificationHistory)
        .where(
            VerificationHistory.accident_id
            == accident.id
        )
        .order_by(
            VerificationHistory.created_at,
            VerificationHistory.id,
        )
    )

    return list(
        db.scalars(statement).all()
    )