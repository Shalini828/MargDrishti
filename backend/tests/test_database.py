from datetime import date
from uuid import uuid4

import pytest

from geoalchemy2.elements import WKTElement
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.db.session import engine
from backend.app.models import (
    FIRDocument,
    AccidentRecord,
    FieldEvidence,
    VerificationHistory,
    GeocodingResult,
    AccidentHotspot,
    HotspotMember,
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
def fir(db):
    document = FIRDocument(
        filename="synthetic_test_fir.pdf",
        file_hash=uuid4().hex + uuid4().hex,
        total_pages=1,
        language="en",
        classification="road_accident",
        processing_status="review_required",
        processing_metadata={"synthetic": True},
        warnings=[],
    )

    db.add(document)
    db.flush()

    return document


@pytest.fixture
def accident(db, fir):
    record = AccidentRecord(
        fir_id=fir.id,
        fir_number="SYN-001/2027",
        accident_date=date(2027, 1, 1),
        accident_location="Synthetic Example Road",
        vehicle_types=["car", "bus"],
        injuries=1,
        deaths=None,
        verification_status="pending",
        extraction_payload={"synthetic": True},
    )

    db.add(record)
    db.flush()

    return record


def test_database_connection(db):
    result = db.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1


def test_fir_creation(db, fir):
    assert fir.id is not None
    assert fir.created_at is not None


def test_fir_retrieval(db, fir):
    result = db.get(FIRDocument, fir.id)

    assert result is not None
    assert result.filename == "synthetic_test_fir.pdf"


def test_fir_update(db, fir):
    fir.processing_status = "incomplete"
    db.flush()
    db.refresh(fir)

    assert fir.processing_status == "incomplete"


def test_accident_creation(db, accident, fir):
    assert accident.id is not None
    assert accident.fir_id == fir.id


def test_unknown_fields_remain_null(db, accident):
    db.refresh(accident)

    assert accident.deaths is None
    assert accident.victim_age is None


def test_jsonb_storage(db, accident):
    db.refresh(accident)

    assert accident.vehicle_types == ["car", "bus"]
    assert accident.extraction_payload["synthetic"] is True


def test_field_evidence(db, accident):
    evidence = FieldEvidence(
        accident_id=accident.id,
        field_name="accident_location",
        page_number=1,
        source_text="Location: Synthetic Example Road",
        extraction_method="digital",
        confidence="high",
        verified=False,
    )

    db.add(evidence)
    db.flush()

    result = db.get(FieldEvidence, evidence.id)

    assert result.accident_id == accident.id
    assert result.page_number == 1
    assert result.confidence == "high"


def test_verification_history(db, accident):
    history = VerificationHistory(
        accident_id=accident.id,
        field_name="accident_location",
        previous_value="Synthetic Example Road",
        corrected_value="Synthetic Example Street",
        action="corrected",
        reviewer_id="synthetic-reviewer",
        reason="Database test correction",
    )

    db.add(history)
    db.flush()
    db.refresh(history)

    assert history.id is not None
    assert history.action == "corrected"
    assert history.corrected_value == "Synthetic Example Street"


def test_geocoding_storage(db, accident):
    result = GeocodingResult(
        accident_id=accident.id,
        original_location=accident.accident_location,
        location=WKTElement(
            "POINT(77.2090 28.6139)",
            srid=4326,
        ),
        provider="synthetic",
        confidence=0.9,
        status="success",
        verified=False,
    )

    db.add(result)
    db.flush()

    assert result.id is not None
    assert result.location is not None


def test_spatial_coordinates(db, accident):
    result = GeocodingResult(
        accident_id=accident.id,
        original_location=accident.accident_location,
        location=WKTElement(
            "POINT(77.2090 28.6139)",
            srid=4326,
        ),
        provider="synthetic",
        status="success",
    )

    db.add(result)
    db.flush()

    coordinates = db.execute(
        text(
            """
            SELECT
                ST_X(location),
                ST_Y(location),
                ST_SRID(location)
            FROM geocoding_results
            WHERE id = :id
            """
        ),
        {"id": result.id},
    ).one()

    assert coordinates[0] == pytest.approx(77.2090)
    assert coordinates[1] == pytest.approx(28.6139)
    assert coordinates[2] == 4326


def test_hotspot_creation(db):
    hotspot = AccidentHotspot(
        name="Synthetic Test Hotspot",
        center=WKTElement(
            "POINT(77.2090 28.6139)",
            srid=4326,
        ),
        accident_count=1,
        risk_score=50.0,
        risk_level="medium",
        radius_meters=100.0,
        period_start=date(2027, 1, 1),
        period_end=date(2027, 1, 2),
        algorithm="DBSCAN",
    )

    db.add(hotspot)
    db.flush()

    assert hotspot.id is not None


def test_hotspot_membership(db, accident):
    hotspot = AccidentHotspot(
        name="Synthetic Membership Test",
        center=WKTElement(
            "POINT(77.2090 28.6139)",
            srid=4326,
        ),
        accident_count=1,
        period_start=date(2027, 1, 1),
        period_end=date(2027, 1, 2),
    )

    db.add(hotspot)
    db.flush()

    member = HotspotMember(
        hotspot_id=hotspot.id,
        accident_id=accident.id,
    )

    db.add(member)
    db.flush()

    result = db.get(
        HotspotMember,
        (hotspot.id, accident.id),
    )

    assert result is not None


def test_negative_injuries_rejected(db, accident):
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            accident.injuries = -1
            db.flush()


def test_invalid_verification_status(db, accident):
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            accident.verification_status = "invalid"
            db.flush()


def test_duplicate_file_hash_rejected(db, fir):
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            duplicate = FIRDocument(
                filename="duplicate.pdf",
                file_hash=fir.file_hash,
                total_pages=1,
            )

            db.add(duplicate)
            db.flush()


def test_fir_delete(db, fir):
    fir_id = fir.id

    db.delete(fir)
    db.flush()

    assert db.get(FIRDocument, fir_id) is None


def test_accident_foreign_key(db):
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            record = AccidentRecord(
                fir_id=uuid4(),
                fir_number="SYN-INVALID",
            )

            db.add(record)
            db.flush()