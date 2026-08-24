"""
Incident Lifecycle Database Model.
"""

from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from ..database import Base


class IncidentStatus(str, enum.Enum):
    DETECTED = "DETECTED"
    VERIFYING = "VERIFYING"
    CONFIRMED = "CONFIRMED"
    ALERT_SENT = "ALERT_SENT"
    RESPONDING = "RESPONDING"
    RESOLVED = "RESOLVED"
    ARCHIVED = "ARCHIVED"
    FALSE_ALARM = "FALSE_ALARM"


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(SQLEnum(IncidentStatus), default=IncidentStatus.DETECTED, index=True, nullable=False)
    
    # Severity & Confidence
    severity = Column(String(64), nullable=False)  # Level 1 — Minor to Level 4 — Critical
    severity_code = Column(Integer, default=1, index=True)  # 1, 2, 3, 4
    confidence_score = Column(Float, default=0.85)  # 0.0 to 1.0
    accident_type = Column(String(128), default="Vehicle Collision")
    
    # Geolocation & Source
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String(512), nullable=False)
    landmark = Column(String(255), nullable=True)
    camera_id = Column(String(64), nullable=True, default="CAM-DEFAULT-01")
    
    # AI Evidence & Details
    vehicles_involved = Column(Integer, default=2)
    evidence_media_url = Column(String(1024), nullable=True)
    explainability_summary = Column(Text, nullable=True)
    explainability_signals = Column(Text, nullable=True)  # JSON-encoded array of signals
    
    # Emergency Response Coordination
    is_simulated = Column(Boolean, default=True)
    reporter_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    assigned_hospital = Column(String(255), nullable=True)
    assigned_police_unit = Column(String(255), nullable=True)
    response_eta_minutes = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    audit_logs = relationship("AuditLog", back_populates="incident", cascade="all, delete-orphan", order_by="AuditLog.timestamp.desc()")
    telemetry_logs = relationship("SensorTelemetryLog", back_populates="incident")
    notifications = relationship("NotificationLog", back_populates="incident", cascade="all, delete-orphan")
