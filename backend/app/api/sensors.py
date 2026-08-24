"""
IoT Sensors & Hardware Telemetry Ingestion API Endpoints.
"""

from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.telemetry import SensorTelemetryLog
from ..schemas.sensor_schemas import (
    TelemetryIngest,
    SensorCrashSimulationRequest,
    SensorOut,
    AccelerometerPayload,
    GyroscopePayload,
    GPSPayload,
)
from ..services.incident_service import IncidentService

try:
    from ai.sensor_fusion import SensorFusionEngine, SensorTelemetryData, AccelerometerData, GyroscopeData, GPSData
except ImportError:
    from ...ai.sensor_fusion import SensorFusionEngine, SensorTelemetryData, AccelerometerData, GyroscopeData, GPSData

router = APIRouter()
fusion_engine = SensorFusionEngine()


@router.post("/telemetry", response_model=SensorOut, status_code=status.HTTP_201_CREATED)
def ingest_telemetry(payload: TelemetryIngest, db: Session = Depends(get_db)):
    """
    Ingests live IoT sensor telemetry (Accelerometer, Gyroscope, GPS, Airbag status).
    Automatically triggers incident creation if crash signatures exceed threshold.
    """
    t_obj = SensorTelemetryData(
        device_id=payload.device_id,
        timestamp=payload.timestamp or datetime.now(timezone.utc).timestamp(),
        accelerometer=AccelerometerData(x=payload.accelerometer.x, y=payload.accelerometer.y, z=payload.accelerometer.z),
        gyroscope=GyroscopeData(
            pitch_rate=payload.gyroscope.pitch_rate,
            roll_rate=payload.gyroscope.roll_rate,
            yaw_rate=payload.gyroscope.yaw_rate,
        ),
        gps=GPSData(
            latitude=payload.gps.latitude,
            longitude=payload.gps.longitude,
            speed_kmh=payload.gps.speed_kmh,
        ),
        airbag_deployed=payload.airbag_deployed,
        impact_sensor_flag=payload.impact_sensor_flag,
    )

    g_mag = t_obj.accelerometer.magnitude_g
    sensor_score, signals = fusion_engine.evaluate_sensor_telemetry(t_obj)

    created_incident_id = None

    # Trigger automatic incident if sensor score indicates crash (e.g. >= 0.65)
    if sensor_score >= 0.65:
        severity_label = "Level 4 — Critical" if (g_mag >= 5.0 or payload.airbag_deployed) else "Level 3 — Severe"
        severity_code = 4 if severity_label == "Level 4 — Critical" else 3

        signals_data = [
            {
                "category": "SENSOR",
                "title": "Hardware Sensor Crash Signature",
                "description": s,
                "impact_weight": "HIGH",
                "value": f"{g_mag:.2f}g",
            }
            for s in signals
        ]

        inc = IncidentService.create_incident(
            db=db,
            title=f"IoT Crash Alert (Device: {payload.device_id})",
            severity=severity_label,
            severity_code=severity_code,
            confidence_score=round(sensor_score, 2),
            accident_type="Vehicle Sensor Impact / Crash Alert",
            latitude=payload.gps.latitude,
            longitude=payload.gps.longitude,
            address=f"Telemetry Coordinates ({payload.gps.latitude:.4f}, {payload.gps.longitude:.4f})",
            landmark="Connected Vehicle / IoT Telemetry Stream",
            camera_id=f"IOT-{payload.device_id[:8]}",
            vehicles_involved=1,
            explainability_summary=f"Automated IoT telemetry detected {severity_label} crash. Peak force: {g_mag:.2f}g.",
            explainability_signals=signals_data,
            is_simulated=True,
        )
        created_incident_id = inc.id

    log = SensorTelemetryLog(
        device_id=payload.device_id,
        timestamp=datetime.now(timezone.utc),
        accel_x=payload.accelerometer.x,
        accel_y=payload.accelerometer.y,
        accel_z=payload.accelerometer.z,
        g_magnitude=round(g_mag, 2),
        pitch_rate=payload.gyroscope.pitch_rate,
        roll_rate=payload.gyroscope.roll_rate,
        yaw_rate=payload.gyroscope.yaw_rate,
        speed_kmh=payload.gps.speed_kmh,
        latitude=payload.gps.latitude,
        longitude=payload.gps.longitude,
        airbag_deployed=payload.airbag_deployed,
        impact_sensor_flag=payload.impact_sensor_flag,
        incident_id=created_incident_id,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.post("/simulate-crash")
def simulate_sensor_crash(payload: SensorCrashSimulationRequest, db: Session = Depends(get_db)):
    """Simulates hardware crash scenarios from pre-configured test presets."""
    preset = payload.preset.upper()

    if preset == "HIGH_G_ROLLOVER":
        ingest_payload = TelemetryIngest(
            device_id=payload.device_id,
            accelerometer=AccelerometerPayload(x=4.5 * 9.81, y=3.2 * 9.81, z=5.8 * 9.81),  # ~8.0g
            gyroscope=GyroscopePayload(pitch_rate=55.0, roll_rate=210.0, yaw_rate=80.0),
            gps=GPSPayload(latitude=payload.latitude, longitude=payload.longitude, speed_kmh=0.0),
            airbag_deployed=True,
            impact_sensor_flag=True,
        )
    elif preset == "MODERATE_IMPACT":
        ingest_payload = TelemetryIngest(
            device_id=payload.device_id,
            accelerometer=AccelerometerPayload(x=3.2 * 9.81, y=1.2 * 9.81, z=2.0 * 9.81),  # ~3.9g
            gyroscope=GyroscopePayload(pitch_rate=15.0, roll_rate=25.0, yaw_rate=30.0),
            gps=GPSPayload(latitude=payload.latitude, longitude=payload.longitude, speed_kmh=8.0),
            airbag_deployed=False,
            impact_sensor_flag=True,
        )
    elif preset == "HARD_BRAKING":
        ingest_payload = TelemetryIngest(
            device_id=payload.device_id,
            accelerometer=AccelerometerPayload(x=0.8 * 9.81, y=0.1 * 9.81, z=1.0 * 9.81),  # ~1.28g
            gyroscope=GyroscopePayload(pitch_rate=2.0, roll_rate=1.0, yaw_rate=0.5),
            gps=GPSPayload(latitude=payload.latitude, longitude=payload.longitude, speed_kmh=0.0),
            airbag_deployed=False,
            impact_sensor_flag=False,
        )
    else:  # NORMAL_CRUISING
        ingest_payload = TelemetryIngest(
            device_id=payload.device_id,
            accelerometer=AccelerometerPayload(x=0.05 * 9.81, y=0.02 * 9.81, z=1.0 * 9.81),
            gyroscope=GyroscopePayload(pitch_rate=0.0, roll_rate=0.0, yaw_rate=0.0),
            gps=GPSPayload(latitude=payload.latitude, longitude=payload.longitude, speed_kmh=55.0),
            airbag_deployed=False,
            impact_sensor_flag=False,
        )

    log_res = ingest_telemetry(ingest_payload, db=db)
    return {
        "status": "SIMULATION_PROCESSED",
        "preset_used": preset,
        "location": payload.location_name,
        "g_force_magnitude": log_res.g_magnitude,
        "incident_triggered": log_res.incident_id is not None,
        "incident_id": log_res.incident_id,
    }


@router.get("/recent", response_model=List[SensorOut])
def get_recent_telemetry(limit: int = 20, db: Session = Depends(get_db)):
    """Returns recent telemetry records."""
    return db.query(SensorTelemetryLog).order_by(SensorTelemetryLog.timestamp.desc()).limit(limit).all()
