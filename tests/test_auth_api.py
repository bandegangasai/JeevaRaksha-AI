"""
API Integration Tests for Authentication, User Profiles, and RBAC.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_root_and_health_endpoints():
    res_root = client.get("/")
    assert res_root.status_code == 200

    res_info = client.get("/api/info")
    assert res_info.status_code == 200
    assert res_info.json()["name"] == "JeevaRaksha AI"

    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "healthy"


def test_user_registration_and_login_flow():
    # 1. Register new citizen
    reg_payload = {
        "email": "test_citizen_01@jeevaraksha.ai",
        "password": "SecurePassword123!",
        "full_name": "Kavita Nair",
        "role": "CITIZEN",
        "phone_number": "+91 99887 66554",
        "blood_group": "AB+",
        "emergency_notes": "No allergies",
    }
    res_reg = client.post("/api/auth/register", json=reg_payload)
    assert res_reg.status_code in [201, 400]  # 400 if already created in persistent db

    # 2. Login
    login_payload = {
        "email": "test_citizen_01@jeevaraksha.ai",
        "password": "SecurePassword123!",
    }
    res_login = client.post("/api/auth/login", json=login_payload)
    assert res_login.status_code == 200
    data = res_login.json()
    assert "access_token" in data
    assert data["role"] == "CITIZEN"

    token = data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Get profile
    res_me = client.get("/api/auth/me", headers=headers)
    assert res_me.status_code == 200
    assert res_me.json()["email"] == "test_citizen_01@jeevaraksha.ai"

    # 4. Add emergency contact
    contact_payload = {
        "name": "Sunil Nair",
        "relationship_type": "Sibling",
        "phone_number": "+91 99887 00001",
        "email": "sunil@example.com",
        "is_primary": True,
    }
    res_contact = client.post("/api/auth/contacts", json=contact_payload, headers=headers)
    assert res_contact.status_code == 201
    contact_id = res_contact.json()["id"]

    # 5. List contacts
    res_list = client.get("/api/auth/contacts", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()) >= 1

    # 6. Delete contact
    res_del = client.delete(f"/api/auth/contacts/{contact_id}", headers=headers)
    assert res_del.status_code == 204


def test_default_seed_accounts_login():
    # Test Admin login
    res_admin = client.post("/api/auth/login", json={"email": "admin@jeevaraksha.ai", "password": "admin123"})
    assert res_admin.status_code == 200
    assert res_admin.json()["role"] == "ADMIN"

    # Test Operator login
    res_op = client.post("/api/auth/login", json={"email": "operator@jeevaraksha.ai", "password": "operator123"})
    assert res_op.status_code == 200
    assert res_op.json()["role"] == "OPERATOR"
