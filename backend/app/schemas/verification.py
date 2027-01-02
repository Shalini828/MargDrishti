from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FieldVerificationRequest(BaseModel):
    field_name: str = Field(
        min_length=1,
        max_length=100,
    )

    value: str | int | list[str] | None

    reviewer_id: str = Field(
        min_length=1,
        max_length=255,
    )

    reason: str = Field(
        min_length=1,
        max_length=2000,
    )


class RecordDecisionRequest(BaseModel):
    reviewer_id: str = Field(
        min_length=1,
        max_length=255,
    )

    reason: str = Field(
        min_length=1,
        max_length=2000,
    )


class VerificationHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    accident_id: UUID
    field_name: str | None
    previous_value: str | int | list | dict | None
    corrected_value: str | int | list | dict | None
    action: str
    reviewer_id: str
    reason: str
    created_at: datetime


class VerificationStatusResponse(BaseModel):
    fir_id: UUID
    accident_id: UUID
    verification_status: str
    total_fields: int
    verified_fields: int
    unverified_fields: list[str]
    verification_completeness: float