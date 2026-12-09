import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer():
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert float(body["fee"]) == 3.00
    assert float(body["total"]) == 103.00


@pytest.mark.parametrize("amount", [5, 1001])
def test_create_transfer_rejects_bad_amount(amount):
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": amount}
    )
    assert response.status_code == 400


def test_create_transfer_rejects_other_customers_recipient():
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 3, "amount": 100}
    )
    assert response.status_code == 400


def test_get_missing_transfer_is_404():
    assert client.get("/transfers/999999").status_code == 404


def test_cancel_twice_gives_409():
    created = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 50}
    ).json()
    first = client.patch(f"/transfers/{created['id']}/cancel")
    second = client.patch(f"/transfers/{created['id']}/cancel")
    assert first.status_code == 200
    assert second.status_code == 409