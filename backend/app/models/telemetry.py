"""
IoT Sensor Telemetry Log Model.
"""

from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from ..database import Base


class SensorTelemetryLog(Base):
    __tablename__ = "sensor_telemetry_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    device_id = Column(String(128), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Accelerometer (m/s^2 or g)
    accel_x = Column(Float, nullable=False)
    accel_y = Column(Float, nullable=False)
    accel_z = Column(Float, nullable=False)
    g_magnitude = Column(Float, nullable=False)
    
    # Gyroscope (deg/s)
    pitch_rate = Column(Float, default=0.0)
    roll_rate = Column(Float, default=0.0)
    yaw_rate = Column(Float, default=0.0)
    
    # GPS
    speed_kmh = Column(Float, default=0.0)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Hardware Flags
    airbag_deployed = Column(Boolean, default=False)
    impact_sensor_flag = Column(Boolean, default=False)
    
    incident_id = Column(String(36), ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    incident = relationship("Incident", back_populates="telemetry_logs")
