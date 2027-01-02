from typing import Protocol
from uuid import UUID

from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Point

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import (
    AccidentRecord,
    GeocodingResult,
)

from backend.app.schemas.geocoding import (
    GeocodingCandidate,
)


class GeocodingProvider(Protocol):

    def geocode(
        self,
        location: str,
    ) -> GeocodingCandidate | None:
        ...


class MockGeocodingProvider:

    def __init__(
        self,
        locations: dict[str, GeocodingCandidate],
    ):
        self.locations = {
            key.strip().casefold(): value
            for key, value in locations.items()
        }

    def geocode(
        self,
        location: str,
    ) -> GeocodingCandidate | None:

        return self.locations.get(
            location.strip().casefold()
        )


def get_verified_accident(
    db: Session,
    fir_id: UUID,
) -> AccidentRecord:

    statement = (
        select(AccidentRecord)
        .where(AccidentRecord.fir_id == fir_id)
        .with_for_update()
    )

    accident = db.execute(
        statement
    ).scalar_one_or_none()

    if accident is None:
        raise LookupError(
            "Accident record not found"
        )

    if accident.verification_status != "verified":
        raise ValueError(
            "Accident record must be verified first"
        )

    if not accident.accident_location:
        raise ValueError(
            "Accident location is missing"
        )

    if not accident.accident_location.strip():
        raise ValueError(
            "Accident location is empty"
        )

    return accident


def get_geocoding_result(
    db: Session,
    accident_id: UUID,
) -> GeocodingResult | None:

    statement = select(GeocodingResult).where(
        GeocodingResult.accident_id == accident_id
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def geocode_accident(
    db: Session,
    fir_id: UUID,
    provider: GeocodingProvider,
) -> GeocodingResult:

    accident = get_verified_accident(
        db,
        fir_id,
    )

    existing = get_geocoding_result(
        db,
        accident.id,
    )

    if existing is not None and existing.verified:
        return existing

    candidate = provider.geocode(
        accident.accident_location
    )

    result = existing

    if result is None:
        result = GeocodingResult(
            accident_id=accident.id,
            original_location=accident.accident_location,
            status="pending",
            verified=False,
        )

        db.add(result)

    result.original_location = (
        accident.accident_location
    )

    if candidate is None:
        result.status = "not_found"
        result.location = None
        result.formatted_address = None
        result.provider = None
        result.confidence = None
        result.verified = False

        db.flush()

        return result

    result.location = from_shape(
        Point(
            candidate.longitude,
            candidate.latitude,
        ),
        srid=4326,
    )

    result.formatted_address = (
        candidate.formatted_address
    )

    result.provider = candidate.provider
    result.confidence = candidate.confidence

    result.status = "geocoded"
    result.verified = False

    db.flush()

    return result


def verify_coordinates(
    db: Session,
    fir_id: UUID,
    latitude: float,
    longitude: float,
    formatted_address: str,
) -> GeocodingResult:

    accident = get_verified_accident(
        db,
        fir_id,
    )

    candidate = GeocodingCandidate(
        latitude=latitude,
        longitude=longitude,
        formatted_address=formatted_address,
        provider="manual",
        confidence=1.0,
    )

    result = get_geocoding_result(
        db,
        accident.id,
    )

    if result is None:
        result = GeocodingResult(
            accident_id=accident.id,
            original_location=accident.accident_location,
            status="pending",
            verified=False,
        )

        db.add(result)

    result.original_location = (
        accident.accident_location
    )

    result.location = from_shape(
        Point(
            candidate.longitude,
            candidate.latitude,
        ),
        srid=4326,
    )

    result.formatted_address = (
        candidate.formatted_address
    )

    result.provider = "manual"
    result.confidence = None
    result.status = "verified"
    result.verified = True

    db.flush()

    return result


def serialize_geocoding_result(
    result: GeocodingResult,
) -> dict:

    latitude = None
    longitude = None

    if result.location is not None:
        point = to_shape(result.location)

        longitude = point.x
        latitude = point.y

    return {
        "id": result.id,
        "accident_id": result.accident_id,
        "original_location": result.original_location,
        "formatted_address": result.formatted_address,
        "latitude": latitude,
        "longitude": longitude,
        "provider": result.provider,
        "confidence": result.confidence,
        "status": result.status,
        "verified": result.verified,
        "created_at": result.created_at,
        "updated_at": result.updated_at,
    }