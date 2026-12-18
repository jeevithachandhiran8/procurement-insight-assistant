
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["total_suppliers"] == 41


def test_lowest_risk_supplier():
    response = client.post(
        "/ask",
        json={"question": "Which supplier has the lowest risk score?"}
    )
    data = response.json()

    assert response.status_code == 200
    assert data["matched_suppliers"] == 1
    assert data["evidence"][0]["supplier_name"] == "Falcon Precision Tools"


def test_highest_risk_supplier():
    response = client.post(
        "/ask",
        json={"question": "Which supplier has the highest risk score?"}
    )
    data = response.json()

    assert response.status_code == 200
    assert data["matched_suppliers"] == 1
    assert data["evidence"][0]["supplier_name"] == "Vanguard Microchips"


def test_iso_guardrail():
    response = client.post(
        "/ask",
        json={"question": "Which suppliers have ISO 27001 certification?"}
    )
    data = response.json()

    assert response.status_code == 200
    assert data["matched_suppliers"] == 0
    assert data["evidence"] == []
