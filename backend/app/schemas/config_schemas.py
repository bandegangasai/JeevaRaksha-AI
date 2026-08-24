"""
System Threshold Configuration Schemas.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ThresholdConfigUpdate(BaseModel):
    confidence_threshold_low: Optional[float] = Field(None, ge=0.0, le=1.0)
    confidence_threshold_medium: Optional[float] = Field(None, ge=0.0, le=1.0)
    confidence_threshold_high: Optional[float] = Field(None, ge=0.0, le=1.0)
    temporal_verification_frames: Optional[int] = Field(None, ge=1, le=30)
    auto_dispatch_enabled: Optional[bool] = None
    video_retention_days: Optional[int] = Field(None, ge=1, le=365)


class ThresholdConfigOut(BaseModel):
    id: str
    config_name: str
    confidence_threshold_low: float
    confidence_threshold_medium: float
    confidence_threshold_high: float
    temporal_verification_frames: int
    auto_dispatch_enabled: bool
    video_retention_days: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
