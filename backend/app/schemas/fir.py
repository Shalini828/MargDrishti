from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FIRDocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    filename: str
    total_pages: int
    language: str | None
    classification: str | None
    processing_status: str
    processing_metadata: dict
    warnings: list
    created_at: datetime
    updated_at: datetime


class AccidentRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    fir_id: UUID
    fir_number: str | None
    police_station: str | None
    accident_date: date | None
    accident_time: time | None
    accident_location: str | None
    vehicle_types: list[str] | None
    victim_age: int | None
    victim_gender: str | None
    severity: str | None
    deaths: int | None
    injuries: int | None
    legal_sections: list[str] | None
    description: str | None
    verification_status: str
    extraction_payload: dict


class FieldEvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    accident_id: UUID
    field_name: str
    page_number: int
    source_text: str
    extraction_method: str
    confidence: str
    verified: bool


class FIRDetailResponse(BaseModel):
    document: FIRDocumentResponse
    accident: AccidentRecordResponse | None


class FIRListResponse(BaseModel):
    items: list[FIRDocumentResponse]
    limit: int
    offset: int
    total: int