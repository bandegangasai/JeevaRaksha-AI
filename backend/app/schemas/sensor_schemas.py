"""
IoT Sensor Telemetry Schemas.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime


class AccelerometerPayload(BaseModel):
    x: float
    y: float
    z: float


class GyroscopePayload(BaseModel):
    pitch_rate: float = 0.0
    roll_rate: float = 0.0
    yaw_rate: float = 0.0


class GPSPayload(BaseModel):
    latitude: float
    longitude: float
    speed_kmh: float = 0.0
    heading: float = 0.0


class TelemetryIngest(BaseModel):
    device_id: str
    timestamp: Optional[float] = None
    accelerometer: AccelerometerPayload
    gyroscope: GyroscopePayload
    gps: GPSPayload
    airbag_deployed: bool = False
    impact_sensor_flag: bool = False


class SensorCrashSimulationRequest(BaseModel):
    device_id: str = "OBD-SIM-INDIA-01"
    preset: str = "HIGH_G_ROLLOVER"
    latitude: float = 12.9716
    longitude: float = 77.5946
    location_name: str = "MG Road, Bengaluru"


class SensorOut(BaseModel):
    id: str
    device_id: str
    timestamp: datetime
    g_magnitude: float
    speed_kmh: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    airbag_deployed: bool
    impact_sensor_flag: bool
    incident_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
