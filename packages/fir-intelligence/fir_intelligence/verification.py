from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

from .accident_models import AccidentRecord
from .prompts import EXTRACTION_FIELDS
from .validator import validate_value


class VerificationChange(BaseModel):

    field_name: str
    previous_value: object = None
    corrected_value: object = None

    action: Literal[
        "confirmed",
        "corrected",
        "cleared"
    ]

    reviewer_id: str
    reason: str

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class VerificationResult(BaseModel):

    record: AccidentRecord

    changes: list[VerificationChange] = Field(
        default_factory=list
    )


def review_field(
    record: AccidentRecord,
    field_name: str,
    value,
    reviewer_id: str,
    reason: str
) -> VerificationResult:

    if record.verification_status != "pending":
        raise ValueError(
            "Only pending records can be edited."
        )

    if field_name not in EXTRACTION_FIELDS:
        raise ValueError("Unknown accident field.")

    if not reviewer_id.strip():
        raise ValueError("Reviewer ID is required.")

    if not reason.strip():
        raise ValueError("Review reason is required.")

    if not validate_value(field_name, value):
        raise ValueError("Invalid corrected value.")

    updated_record = record.model_copy(deep=True)

    field = getattr(
        updated_record,
        field_name
    )

    previous_value = field.value

    if value is None:
        action = "cleared"

    elif previous_value == value:
        action = "confirmed"

    else:
        action = "corrected"

    field.value = value
    field.verified = True

    if action != "confirmed":
        field.evidence = []

    if value is None:
        field.confidence = "unknown"

    elif action == "corrected":
        field.confidence = "unknown"

    change = VerificationChange(
        field_name=field_name,
        previous_value=previous_value,
        corrected_value=value,
        action=action,
        reviewer_id=reviewer_id,
        reason=reason
    )

    return VerificationResult(
        record=updated_record,
        changes=[change]
    )


def get_unverified_fields(
    record: AccidentRecord
) -> list[str]:

    return [
        name
        for name in EXTRACTION_FIELDS
        if not getattr(record, name).verified
    ]


def approve_record(
    record: AccidentRecord
) -> AccidentRecord:

    if record.verification_status != "pending":
        raise ValueError("Record is not pending.")

    unverified = get_unverified_fields(record)

    if unverified:
        raise ValueError(
            "Unverified fields remain: "
            + ", ".join(unverified)
        )

    required_fields = [
        "fir_number",
        "accident_date",
        "accident_location"
    ]

    missing = [
        name
        for name in required_fields
        if getattr(record, name).value is None
    ]

    if missing:
        raise ValueError(
            "Required fields are missing: "
            + ", ".join(missing)
        )

    updated_record = record.model_copy(deep=True)

    updated_record.verification_status = "verified"

    return updated_record


def reject_record(
    record: AccidentRecord
) -> AccidentRecord:

    if record.verification_status != "pending":
        raise ValueError("Record is not pending.")

    updated_record = record.model_copy(deep=True)

    updated_record.verification_status = "rejected"

    return updated_record