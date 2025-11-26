from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

API_KEY_HEADER = {"X-API-Key": "local-dev-key"}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "environment" in data


def test_score_endpoint_high_risk():
    payload = {
        "amount": 2000.0,
        "country": "KP",
        "merchant": "crypto_exchange",
    }
    response = client.post("/score", json=payload, headers=API_KEY_HEADER)
    assert response.status_code == 200

    data = response.json()
    assert "risk_score" in data
    assert isinstance(data["risk_score"], float)
    assert data["risk_score"] == 1.0  # max due to combined rules


def test_score_endpoint_low_risk():
    payload = {
        "amount": 10.0,
        "country": "IE",
        "merchant": "coffee_shop",
    }
    response = client.post("/score", json=payload, headers=API_KEY_HEADER)
    assert response.status_code == 200

    data = response.json()
    assert "risk_score" in data
    assert isinstance(data["risk_score"], float)
    # Just base score
    assert data["risk_score"] == 0.1


def test_score_endpoint_rejects_missing_api_key():
    payload = {
        "amount": 10.0,
        "country": "IE",
        "merchant": "coffee_shop",
    }
    response = client.post("/score", json=payload)
    assert response.status_code == 401
