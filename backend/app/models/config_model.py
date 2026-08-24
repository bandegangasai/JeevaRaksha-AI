"""
Dynamic System Configuration Model.
"""

from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime
from datetime import datetime
import uuid

from ..database import Base


class SystemThresholdConfig(Base):
    __tablename__ = "system_threshold_configs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    config_name = Column(String(128), default="default", unique=True)
    confidence_threshold_low = Column(Float, default=0.40)
    confidence_threshold_medium = Column(Float, default=0.65)
    confidence_threshold_high = Column(Float, default=0.85)
    temporal_verification_frames = Column(Integer, default=6)
    auto_dispatch_enabled = Column(Boolean, default=True)
    video_retention_days = Column(Integer, default=30)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
