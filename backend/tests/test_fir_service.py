from datetime import date
from uuid import uuid4

import pymupdf
import pytest

from sqlalchemy.orm import Session

from backend.app.db.session import engine

from backend.app.services.fir_service import (
    calculate_file_hash,
    process_and_store_fir,
    find_fir_by_hash,
    get_fir,
    get_accident_record,
    get_field_evidence,
    list_firs,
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


def create_pdf(path, content):
    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (50, 50),
            content,
            fontsize=11,
        )

        document.save(str(path))

    return path


@pytest.fixture
def synthetic_fir(tmp_path):
    content = (
        "SYNTHETIC ROAD ACCIDENT FIR\n"
        "FIR Number: 301/2026\n"
        "Accident Date: 15/12/2026\n"
        "Accident Location: Example Road\n"
        "Vehicles Involved: Car and Bus\n"
        "Number of Injured: 1\n"
        "A road accident occurred at Example Road.\n"
        f"Test reference: {uuid4().hex}"
    )

    return create_pdf(
        tmp_path / "synthetic_fir.pdf",
        content,
    )


def test_file_hash(synthetic_fir):
    result = calculate_file_hash(synthetic_fir)

    assert len(result) == 64
    assert result == calculate_file_hash(synthetic_fir)


def test_process_and_store_fir(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    assert document.id is not None
    assert document.classification == "road_accident"
    assert document.processing_status == "review_required"
    assert document.total_pages == 1


def test_original_filename(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
        original_filename="demo_fir.pdf",
    )

    assert document.filename == "demo_fir.pdf"


def test_fir_retrieval(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    db.expire_all()

    retrieved = get_fir(db, document.id)

    assert retrieved is not None
    assert retrieved.id == document.id


def test_hash_lookup(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    retrieved = find_fir_by_hash(
        db,
        calculate_file_hash(synthetic_fir),
    )

    assert retrieved.id == document.id


def test_accident_record_storage(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    db.expire_all()

    accident = get_accident_record(
        db,
        document.id,
    )

    assert accident is not None
    assert accident.fir_number == "301/2026"
    assert accident.accident_location == "Example Road"
    assert accident.accident_date == date(2026, 12, 15)
    assert accident.verification_status == "pending"


def test_vehicle_types_storage(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    accident = get_accident_record(
        db,
        document.id,
    )

    assert accident.vehicle_types is not None
    assert "car" in accident.vehicle_types
    assert "bus" in accident.vehicle_types


def test_unknown_fields_preserved(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    accident = get_accident_record(
        db,
        document.id,
    )

    assert accident.victim_age is None
    assert accident.victim_gender is None
    assert accident.deaths is None


def test_evidence_storage(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    accident = get_accident_record(
        db,
        document.id,
    )

    evidence = get_field_evidence(
        db,
        accident.id,
    )

    assert len(evidence) > 0

    location_evidence = [
        item
        for item in evidence
        if item.field_name == "accident_location"
    ]

    assert len(location_evidence) > 0
    assert location_evidence[0].page_number == 1
    assert "Example Road" in location_evidence[0].source_text
    assert location_evidence[0].verified is False


def test_extraction_payload(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    accident = get_accident_record(
        db,
        document.id,
    )

    payload = accident.extraction_payload

    assert payload["fir_number"]["value"] == "301/2026"
    assert payload["accident_location"]["value"] == "Example Road"


def test_duplicate_fir_detection(db, synthetic_fir):
    first = process_and_store_fir(
        db,
        synthetic_fir,
    )

    second = process_and_store_fir(
        db,
        synthetic_fir,
    )

    assert first.id == second.id


def test_processing_metadata(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    metadata = document.processing_metadata

    assert metadata["total_pages"] == 1
    assert metadata["total_fields"] == 13
    assert metadata["extraction_mode"] == "offline"


def test_non_accident_fir(db, tmp_path):
    path = create_pdf(
        tmp_path / "synthetic_theft.pdf",
        (
            "SYNTHETIC FIR\n"
            "FIR Number: 501/2026\n"
            "Complaint regarding theft and burglary.\n"
            "The complainant reported stolen property.\n"
            f"Test reference: {uuid4().hex}"
        ),
    )

    document = process_and_store_fir(db, path)

    assert document.classification == "non_accident"
    assert get_accident_record(db, document.id) is None


def test_list_firs(db, synthetic_fir):
    document = process_and_store_fir(
        db,
        synthetic_fir,
    )

    results = list_firs(db, limit=100)

    assert any(
        item.id == document.id
        for item in results
    )


def test_invalid_pagination(db):
    with pytest.raises(ValueError):
        list_firs(db, limit=0)

    with pytest.raises(ValueError):
        list_firs(db, limit=101)

    with pytest.raises(ValueError):
        list_firs(db, offset=-1)


def test_missing_file(db, tmp_path):
    with pytest.raises(ValueError):
        process_and_store_fir(
            db,
            tmp_path / "missing.pdf",
        )


def test_unsupported_file(db, tmp_path):
    path = tmp_path / "invalid.txt"
    path.write_text("Synthetic test document")

    with pytest.raises(ValueError):
        process_and_store_fir(db, path)


def test_corrupted_pdf(db, tmp_path):
    path = tmp_path / "corrupted.pdf"
    path.write_bytes(b"This is not a valid PDF")

    with pytest.raises(ValueError):
        process_and_store_fir(db, path)
