"""
API Integration Tests for Citizen One-Tap SOS Workflow.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_citizen_sos_trigger_and_cancellation():
    # 1. Login as citizen
    res_login = client.post("/api/auth/login", json={"email": "citizen@jeevaraksha.ai", "password": "citizen123"})
    assert res_login.status_code == 200
    token = res_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Trigger SOS
    sos_payload = {
        "latitude": 12.9716,
        "longitude": 77.5946,
        "address": "Brigade Road, Bengaluru",
        "emergency_type": "Pedestrian Stumble / Emergency Request",
        "medical_notes": "Asthma patient",
        "blood_group": "O+",
    }
    res_sos = client.post("/api/sos/trigger", json=sos_payload, headers=headers)
    assert res_sos.status_code == 200
    sos_data = res_sos.json()
    incident_id = sos_data["incident_id"]
    assert sos_data["status"] == "EMERGENCY_DISPATCH_TRIGGERED"
    assert sos_data["cancellation_window_seconds"] == 10

    # 3. Verify incident created in DB
    res_inc = client.get(f"/api/incidents/{incident_id}")
    assert res_inc.status_code == 200
    assert "Citizen SOS" in res_inc.json()["title"]

    # 4. Cancel SOS
    cancel_payload = {
        "sos_incident_id": incident_id,
        "cancel_reason": "Accidental trigger during app exploration",
    }
    res_cancel = client.post("/api/sos/cancel", json=cancel_payload, headers=headers)
    assert res_cancel.status_code == 200
    assert res_cancel.json()["status"] == "SOS_CANCELLED"

    # 5. Verify status updated to FALSE_ALARM and audit trail recorded
    res_inc_post = client.get(f"/api/incidents/{incident_id}")
    assert res_inc_post.status_code == 200
    assert res_inc_post.json()["status"] == "FALSE_ALARM"

    res_audit = client.get(f"/api/audit/incident/{incident_id}")
    assert res_audit.status_code == 200
    assert any("SOS_CANCELLED" in log["action"] for log in res_audit.json())
