from uuid import uuid4

import pymupdf
import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.db.session import engine, get_db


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


def create_pdf(content):
    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (50, 50),
            content,
            fontsize=11,
        )

        return document.tobytes()


@pytest.fixture
def synthetic_pdf():
    return create_pdf(
        "SYNTHETIC ROAD ACCIDENT FIR\n"
        "FIR Number: 701/2027\n"
        "Accident Date: 01/01/2027\n"
        "Accident Location: Example Road\n"
        "Vehicles Involved: Car and Bus\n"
        "Number of Injured: 1\n"
        "A road accident occurred at Example Road.\n"
        f"Test reference: {uuid4().hex}"
    )


def upload_pdf(client, content, filename="synthetic.pdf"):
    return client.post(
        "/api/firs/upload",
        files={
            "file": (
                filename,
                content,
                "application/pdf",
            )
        },
    )


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_database_health_endpoint(client):
    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json()["status"] == "connected"


def test_upload_fir(client, synthetic_pdf):
    response = upload_pdf(client, synthetic_pdf)

    assert response.status_code == 200

    data = response.json()

    assert data["document"]["classification"] == "road_accident"
    assert data["document"]["processing_status"] == "review_required"
    assert data["accident"]["fir_number"] == "701/2027"
    assert data["accident"]["verification_status"] == "pending"


def test_retrieve_fir(client, synthetic_pdf):
    uploaded = upload_pdf(
        client,
        synthetic_pdf,
    ).json()

    fir_id = uploaded["document"]["id"]

    response = client.get(
        f"/api/firs/{fir_id}"
    )

    assert response.status_code == 200
    assert response.json()["document"]["id"] == fir_id


def test_retrieve_evidence(client, synthetic_pdf):
    uploaded = upload_pdf(
        client,
        synthetic_pdf,
    ).json()

    fir_id = uploaded["document"]["id"]

    response = client.get(
        f"/api/firs/{fir_id}/evidence"
    )

    assert response.status_code == 200

    evidence = response.json()

    assert len(evidence) > 0

    assert any(
        item["field_name"] == "accident_location"
        for item in evidence
    )


def test_duplicate_upload(client, synthetic_pdf):
    first = upload_pdf(client, synthetic_pdf)
    second = upload_pdf(client, synthetic_pdf)

    assert first.status_code == 200
    assert second.status_code == 200

    assert (
        first.json()["document"]["id"]
        == second.json()["document"]["id"]
    )


def test_list_firs(client, synthetic_pdf):
    uploaded = upload_pdf(
        client,
        synthetic_pdf,
    ).json()

    fir_id = uploaded["document"]["id"]

    response = client.get(
        "/api/firs?limit=100&offset=0"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 1

    assert any(
        item["id"] == fir_id
        for item in data["items"]
    )


def test_pagination(client):
    response = client.get(
        "/api/firs?limit=1&offset=0"
    )

    assert response.status_code == 200
    assert response.json()["limit"] == 1
    assert len(response.json()["items"]) <= 1


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=101",
        "offset=-1",
    ],
)
def test_invalid_pagination(client, query):
    response = client.get(
        f"/api/firs?{query}"
    )

    assert response.status_code == 422


def test_missing_fir(client):
    response = client.get(
        f"/api/firs/{uuid4()}"
    )

    assert response.status_code == 404


def test_missing_fir_evidence(client):
    response = client.get(
        f"/api/firs/{uuid4()}/evidence"
    )

    assert response.status_code == 404


def test_invalid_uuid(client):
    response = client.get(
        "/api/firs/invalid-uuid"
    )

    assert response.status_code == 422


def test_unsupported_file(client):
    response = upload_pdf(
        client,
        b"Invalid file",
        filename="example.txt",
    )

    assert response.status_code == 415


def test_empty_pdf(client):
    response = upload_pdf(
        client,
        b"",
    )

    assert response.status_code == 400


def test_corrupted_pdf(client):
    response = upload_pdf(
        client,
        b"This is not a PDF",
    )

    assert response.status_code == 422


def test_oversized_pdf(client):
    content = b"x" * (20 * 1024 * 1024 + 1)

    response = upload_pdf(
        client,
        content,
    )

    assert response.status_code == 413


def test_missing_upload_file(client):
    response = client.post(
        "/api/firs/upload"
    )

    assert response.status_code == 422


def test_non_accident_upload(client):
    content = create_pdf(
        "SYNTHETIC FIR\n"
        "FIR Number: 702/2027\n"
        "Complaint regarding theft and burglary.\n"
        "The complainant reported stolen property.\n"
        f"Test reference: {uuid4().hex}"
    )

    response = upload_pdf(client, content)

    assert response.status_code == 200

    data = response.json()

    assert data["document"]["classification"] == "non_accident"
    assert data["accident"] is None

    fir_id = data["document"]["id"]

    evidence = client.get(
        f"/api/firs/{fir_id}/evidence"
    )

    assert evidence.status_code == 200
    assert evidence.json() == []