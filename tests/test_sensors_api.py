"""
API Tests for IoT Sensors & Telemetry Ingestion.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_sensor_telemetry_normal_cruising_no_crash():
    payload = {
        "device_id": "TEST-OBD-NORM-01",
        "accelerometer": {"x": 0.05, "y": 0.02, "z": 9.81},
        "gyroscope": {"pitch_rate": 0.0, "roll_rate": 0.0, "yaw_rate": 0.0},
        "gps": {"latitude": 12.97, "longitude": 77.59, "speed_kmh": 60.0},
        "airbag_deployed": False,
        "impact_sensor_flag": False,
    }
    res = client.post("/api/sensors/telemetry", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["incident_id"] is None, "Normal cruising must not trigger an incident"


def test_sensor_telemetry_severe_impact_triggers_incident():
    payload = {
        "device_id": "TEST-OBD-CRASH-01",
        "accelerometer": {"x": 4.5 * 9.81, "y": 3.2 * 9.81, "z": 5.0 * 9.81},  # ~7.5g
        "gyroscope": {"pitch_rate": 45.0, "roll_rate": 185.0, "yaw_rate": 60.0},
        "gps": {"latitude": 12.97, "longitude": 77.59, "speed_kmh": 0.0},
        "airbag_deployed": True,
        "impact_sensor_flag": True,
    }
    res = client.post("/api/sensors/telemetry", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["incident_id"] is not None, "Severe impact must trigger an incident"


def test_sensor_preset_simulation():
    sim_payload = {
        "device_id": "SIM-UNIT-99",
        "preset": "HIGH_G_ROLLOVER",
        "latitude": 18.75,
        "longitude": 73.37,
        "location_name": "Mumbai-Pune Expressway",
    }
    res = client.post("/api/sensors/simulate-crash", json=sim_payload)
    assert res.status_code == 200
    assert res.json()["incident_triggered"] is True
