"""
API Integration Tests for Incident Lifecycle, State Machine & Audit Trail.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def get_auth_token(email: str = "operator@jeevaraksha.ai", password: str = "operator123") -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    return res.json()["access_token"]


def test_incident_creation_and_lifecycle_state_transitions():
    token = get_auth_token("operator@jeevaraksha.ai", "operator123")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create a new incident
    create_payload = {
        "title": "Integration Test Collision",
        "severity": "Level 3 — Severe",
        "severity_code": 3,
        "confidence_score": 0.88,
        "accident_type": "Two-Vehicle Collision",
        "latitude": 12.9716,
        "longitude": 77.5946,
        "address": "Kasturba Road, Bengaluru",
        "landmark=" : "Near Cubbon Park Gate",
        "vehicles_involved": 2,
        "is_simulated": True,
    }
    res_create = client.post("/api/incidents", json=create_payload, headers=headers)
    assert res_create.status_code == 201
    inc_data = res_create.json()
    inc_id = inc_data["id"]
    assert inc_data["status"] in ["CONFIRMED", "VERIFYING", "DETECTED"]
    assert inc_data["assigned_hospital"] is not None

    # 2. Advance to RESPONDING
    res_resp = client.patch(
        f"/api/incidents/{inc_id}/status",
        json={"status": "RESPONDING", "reasoning": "First responder ambulance unit dispatched."},
        headers=headers,
    )
    assert res_resp.status_code == 200
    assert res_resp.json()["status"] == "RESPONDING"

    # 3. Advance to RESOLVED
    res_res = client.patch(
        f"/api/incidents/{inc_id}/status",
        json={"status": "RESOLVED", "reasoning": "Patients transported and road cleared."},
        headers=headers,
    )
    assert res_res.status_code == 200
    assert res_res.json()["status"] == "RESOLVED"

    # 4. Verify Immutable Audit Trail
    res_audit = client.get(f"/api/audit/incident/{inc_id}")
    assert res_audit.status_code == 200
    audit_logs = res_audit.json()
    assert len(audit_logs) >= 3, "All lifecycle transitions must be logged in audit trail"
    actions = [a["action"] for a in audit_logs]
    assert any("STATUS_TRANSITION_RESPONDING" in act for act in actions)
    assert any("STATUS_TRANSITION_RESOLVED" in act for act in actions)


def test_incident_kpi_summary():
    res = client.get("/api/incidents/summary/kpis")
    assert res.status_code == 200
    data = res.json()
    assert "total_incidents" in data
    assert "active_incidents" in data
    assert "average_response_time_minutes" in data
    assert data["total_incidents"] >= 1


def test_public_safety_analytics_endpoints():
    res = client.get("/api/analytics/summary")
    assert res.status_code == 200
    data = res.json()
    assert len(data["hotspots"]) >= 1
    assert len(data["hourly_distribution"]) >= 1
    assert "Two-Wheelers / Motorcycles" in data["vehicle_distribution"]
