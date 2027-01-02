from uuid import uuid4

import pymupdf
import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.db.session import engine, get_db
from backend.app.services.fir_service import EXTRACTION_FIELDS


@pytest.fixture
def client():
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    def override_get_db():
        try:
            yield session
        except Exception:
            session.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)

        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def fir_id(client):
    content = (
        "SYNTHETIC ROAD ACCIDENT FIR\n"
        "FIR Number: 901/2027\n"
        "Accident Date: 01/01/2027\n"
        "Accident Location: Example Road\n"
        "Vehicles Involved: Car and Bus\n"
        "Number of Injured: 1\n"
        "A road accident occurred at Example Road.\n"
        f"Test reference: {uuid4().hex}"
    )

    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (50, 50),
            content,
            fontsize=11,
        )

        pdf_bytes = document.tobytes()

    response = client.post(
        "/api/firs/upload",
        files={
            "file": (
                "verification_api_test.pdf",
                pdf_bytes,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200

    return response.json()["document"]["id"]


def verify_field(client, fir_id, field_name, value):
    return client.patch(
        f"/api/firs/{fir_id}/verify",
        json={
            "field_name": field_name,
            "value": value,
            "reviewer_id": "demo-reviewer",
            "reason": "Synthetic verification test",
        },
    )


def decision_payload():
    return {
        "reviewer_id": "demo-reviewer",
        "reason": "Synthetic decision test",
    }


def test_initial_status(client, fir_id):
    response = client.get(
        f"/api/firs/{fir_id}/verification-status"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["verification_status"] == "pending"
    assert data["total_fields"] == 13
    assert data["verified_fields"] == 0


def test_initial_history(client, fir_id):
    response = client.get(
        f"/api/firs/{fir_id}/verification-history"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_confirm_field(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "fir_number",
        "901/2027",
    )

    assert response.status_code == 200
    assert response.json()["fir_number"] == "901/2027"


def test_correct_field(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "accident_location",
        "Corrected Example Road",
    )

    assert response.status_code == 200

    assert response.json()["accident_location"] == (
        "Corrected Example Road"
    )


def test_clear_field(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "injuries",
        None,
    )

    assert response.status_code == 200
    assert response.json()["injuries"] is None


def test_verification_progress(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "fir_number",
        "901/2027",
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/firs/{fir_id}/verification-status"
    )

    data = response.json()

    assert data["verified_fields"] == 1
    assert len(data["unverified_fields"]) == 12


def test_verification_history(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "accident_location",
        "Corrected Example Road",
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/firs/{fir_id}/verification-history"
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 1
    assert history[0]["action"] == "corrected"
    assert history[0]["previous_value"] == "Example Road"
    assert history[0]["corrected_value"] == (
        "Corrected Example Road"
    )


def test_invalid_field(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "invalid_field",
        "test",
    )

    assert response.status_code == 422


def test_invalid_value(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "injuries",
        -1,
    )

    assert response.status_code == 422


def test_missing_reviewer(client, fir_id):
    response = client.patch(
        f"/api/firs/{fir_id}/verify",
        json={
            "field_name": "fir_number",
            "value": "901/2027",
            "reason": "Test",
        },
    )

    assert response.status_code == 422


def test_empty_reason(client, fir_id):
    response = client.patch(
        f"/api/firs/{fir_id}/verify",
        json={
            "field_name": "fir_number",
            "value": "901/2027",
            "reviewer_id": "demo-reviewer",
            "reason": "",
        },
    )

    assert response.status_code == 422


def test_premature_approval(client, fir_id):
    response = client.post(
        f"/api/firs/{fir_id}/approve",
        json=decision_payload(),
    )

    assert response.status_code == 422


def test_full_review_and_approval(client, fir_id):
    response = client.get(
        f"/api/firs/{fir_id}"
    )

    assert response.status_code == 200

    payload = response.json()["accident"][
        "extraction_payload"
    ]

    for field_name in EXTRACTION_FIELDS:
        response = verify_field(
            client,
            fir_id,
            field_name,
            payload[field_name]["value"],
        )

        assert response.status_code == 200

    response = client.post(
        f"/api/firs/{fir_id}/approve",
        json=decision_payload(),
    )

    assert response.status_code == 200

    assert response.json()["verification_status"] == (
        "verified"
    )

    response = client.get(
        f"/api/firs/{fir_id}/verification-status"
    )

    assert response.json()["verified_fields"] == 13
    assert response.json()["verification_completeness"] == 100


def test_reject_record(client, fir_id):
    response = client.post(
        f"/api/firs/{fir_id}/reject",
        json=decision_payload(),
    )

    assert response.status_code == 200

    assert response.json()["verification_status"] == (
        "rejected"
    )


def test_cannot_edit_rejected_record(client, fir_id):
    response = client.post(
        f"/api/firs/{fir_id}/reject",
        json=decision_payload(),
    )

    assert response.status_code == 200

    response = verify_field(
        client,
        fir_id,
        "fir_number",
        "902/2027",
    )

    assert response.status_code == 422


def test_rejection_history(client, fir_id):
    response = client.post(
        f"/api/firs/{fir_id}/reject",
        json=decision_payload(),
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/firs/{fir_id}/verification-history"
    )

    history = response.json()

    assert len(history) == 1
    assert history[0]["action"] == "rejected"


@pytest.mark.parametrize(
    "endpoint",
    [
        "verification-status",
        "verification-history",
    ],
)
def test_missing_record(client, endpoint):
    response = client.get(
        f"/api/firs/{uuid4()}/{endpoint}"
    )

    assert response.status_code == 404


def test_invalid_uuid(client):
    response = client.get(
        "/api/firs/invalid-id/verification-status"
    )

    assert response.status_code == 422


def test_correction_persisted(client, fir_id):
    response = verify_field(
        client,
        fir_id,
        "accident_location",
        "Updated Example Road",
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/firs/{fir_id}"
    )

    assert response.status_code == 200

    assert response.json()["accident"][
        "accident_location"
    ] == "Updated Example Road"