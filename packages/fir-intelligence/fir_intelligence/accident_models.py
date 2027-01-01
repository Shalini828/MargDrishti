from typing import Literal, Generic, TypeVar

from pydantic import BaseModel, Field


T = TypeVar("T")


class SourceEvidence(BaseModel):
    page_number: int = Field(ge=1)
    source_text: str
    extraction_method: str = "digital"


class ExtractedField(BaseModel, Generic[T]):
    value: T | None = None

    evidence: list[SourceEvidence] = Field(
        default_factory=list
    )

    confidence: Literal[
        "high",
        "medium",
        "low",
        "unknown"
    ] = "unknown"

    verified: bool = False


class AccidentRecord(BaseModel):

    filename: str

    fir_number: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    police_station: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    accident_date: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    accident_time: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    accident_location: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    vehicle_types: ExtractedField[list[str]] = Field(
        default_factory=ExtractedField[list[str]]
    )

    victim_age: ExtractedField[int] = Field(
        default_factory=ExtractedField[int]
    )

    victim_gender: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    severity: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    deaths: ExtractedField[int] = Field(
        default_factory=ExtractedField[int]
    )

    injuries: ExtractedField[int] = Field(
        default_factory=ExtractedField[int]
    )

    legal_sections: ExtractedField[list[str]] = Field(
        default_factory=ExtractedField[list[str]]
    )

    description: ExtractedField[str] = Field(
        default_factory=ExtractedField[str]
    )

    verification_status: Literal[
        "pending",
        "verified",
        "rejected"
    ] = "pending"

    warnings: list[str] = Field(
        default_factory=list
    )