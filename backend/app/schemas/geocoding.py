from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class GeocodingCandidate(BaseModel):
    model_config = ConfigDict(
        allow_inf_nan=False,
        str_strip_whitespace=True,
    )

    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )

    formatted_address: str = Field(
        min_length=1,
        max_length=2000,
    )

    provider: str = Field(
        min_length=1,
        max_length=100,
    )

    confidence: float = Field(
        ge=0,
        le=1,
    )


class GeocodingResponse(BaseModel):
    id: UUID
    accident_id: UUID

    original_location: str
    formatted_address: str | None

    latitude: float | None
    longitude: float | None

    provider: str | None
    confidence: float | None

    status: str
    verified: bool

    created_at: datetime
    updated_at: datetime


class CoordinateVerificationRequest(BaseModel):
    model_config = ConfigDict(
        allow_inf_nan=False,
        str_strip_whitespace=True,
    )

    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )

    formatted_address: str = Field(
        min_length=1,
        max_length=2000,
    )