from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_healthcheck():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_document_accepts_valid_payload_and_saves_it():
    payload = {
        "document_id": "INV-1001",
        "customer_email": "customer@example.com",
        "amount": 149.99,
        "currency": "USD",
        "items": [{"sku": "SKU-RED-001", "quantity": 2}],
    }

    response = client.post("/documents", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "accepted"
    assert isinstance(body["record_id"], int)
    assert body["payload"] == payload

    stored_response = client.get(f"/documents/{body['record_id']}")

    assert stored_response.status_code == 200
    assert stored_response.json()["payload"] == payload


def test_create_document_rejects_invalid_payload():
    payload = {
        "document_id": "INV-1001",
        "customer_email": "not-an-email",
        "amount": -1,
        "currency": "AUD",
        "items": [],
    }

    response = client.post("/documents", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert body["status"] == "rejected"
    assert len(body["errors"]) == 4


def test_get_document_returns_404_for_unknown_record():
    response = client.get("/documents/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Document not found."}
