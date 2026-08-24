"""
System Threshold Configuration API Endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from ..database import get_db
from ..models.config_model import SystemThresholdConfig
from ..models.user import User
from ..schemas.config_schemas import ThresholdConfigUpdate, ThresholdConfigOut
from ..services.auth_service import require_roles

router = APIRouter()


@router.get("/thresholds", response_model=ThresholdConfigOut)
def get_threshold_config(db: Session = Depends(get_db)):
    """Retrieves current AI detection confidence thresholds and policy settings."""
    cfg = db.query(SystemThresholdConfig).filter(SystemThresholdConfig.config_name == "default").first()
    if not cfg:
        cfg = SystemThresholdConfig(
            config_name="default",
            confidence_threshold_low=0.40,
            confidence_threshold_medium=0.65,
            confidence_threshold_high=0.85,
            temporal_verification_frames=6,
            auto_dispatch_enabled=True,
            video_retention_days=30,
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


@router.put("/thresholds", response_model=ThresholdConfigOut)
def update_threshold_config(
    payload: ThresholdConfigUpdate,
    current_user: User = Depends(require_roles(["ADMIN"])),
    db: Session = Depends(get_db),
):
    """Updates AI detection thresholds and system policies (Admin only)."""
    cfg = db.query(SystemThresholdConfig).filter(SystemThresholdConfig.config_name == "default").first()
    if not cfg:
        cfg = SystemThresholdConfig(config_name="default")
        db.add(cfg)

    if payload.confidence_threshold_low is not None:
        cfg.confidence_threshold_low = payload.confidence_threshold_low
    if payload.confidence_threshold_medium is not None:
        cfg.confidence_threshold_medium = payload.confidence_threshold_medium
    if payload.confidence_threshold_high is not None:
        cfg.confidence_threshold_high = payload.confidence_threshold_high
    if payload.temporal_verification_frames is not None:
        cfg.temporal_verification_frames = payload.temporal_verification_frames
    if payload.auto_dispatch_enabled is not None:
        cfg.auto_dispatch_enabled = payload.auto_dispatch_enabled
    if payload.video_retention_days is not None:
        cfg.video_retention_days = payload.video_retention_days

    cfg.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(cfg)
    return cfg
