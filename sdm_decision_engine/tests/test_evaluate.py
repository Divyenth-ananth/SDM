import json
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_deterministic_behavior():
    payload = {
        "structured": {
            "age": 68,
            "income_verified": True,
            "guardian_available": True,
            "medical_condition": "early dementia"
        },
        "unstructured": "Patient has occasional confusion but stable family support."
    }

    r1 = client.post("/evaluate", json={"structured": payload["structured"], "unstructured": payload["unstructured"]})
    r2 = client.post("/evaluate", json={"structured": payload["structured"], "unstructured": payload["unstructured"]})

    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json() == r2.json()


def test_unknown_field_detection():
    payload = {"structured": {"age": None}, "unstructured": ""}
    r = client.post("/evaluate", json=payload)
    out = r.json()
    assert "medication_adherence_history" in out["unknowns"] or "unstructured_context" in out["unknowns"]


def test_escalation_on_low_confidence():
    # Construct a case with many unknowns to force low confidence
    payload = {"structured": {}, "unstructured": ""}
    r = client.post("/evaluate", json=payload)
    out = r.json()
    assert out["decision"] == "escalate"


def test_contradiction_detection():
    # Structured says guardian available, text denies family support -> contradiction
    payload = {
        "structured": {"guardian_available": True, "income_verified": True},
        "unstructured": "No family support; guardian not present."
    }
    r = client.post("/evaluate", json=payload)
    out = r.json()
    assert any(u.startswith("contradiction:guardian") for u in out["unknowns"]) or "contradiction_guardian" in out.get("contributing_signals", [])


def test_hedging_detection_reduces_confidence():
    payload_clear = {
        "structured": {"guardian_available": True, "income_verified": True},
        "unstructured": "Guardian present and family support stable."
    }
    payload_hedge = {
        "structured": {"guardian_available": True, "income_verified": True},
        "unstructured": "Guardian present but sometimes appears to be unreliable."
    }
    r1 = client.post("/evaluate", json=payload_clear)
    r2 = client.post("/evaluate", json=payload_hedge)
    assert r1.json()["confidence_score"] >= r2.json()["confidence_score"]
