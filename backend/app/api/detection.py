"""
AI Computer Vision & Video Detection API Endpoints.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session
import json

from ..database import get_db
from ..models.user import User
from ..schemas.incident_schemas import IncidentOut
from ..services.auth_service import get_current_user
from ..services.incident_service import IncidentService

try:
    from ai.detector import AccidentDetector
    from ai.demo_scenarios import get_benchmark_scenarios
except ImportError:
    from ...ai.detector import AccidentDetector
    from ...ai.demo_scenarios import get_benchmark_scenarios

router = APIRouter()
detector_engine = AccidentDetector(confidence_threshold=0.65)


@router.get("/benchmark-scenarios")
def list_benchmark_scenarios():
    """Lists available pre-configured benchmark scenarios for demonstration & testing."""
    scenarios = get_benchmark_scenarios()
    output = []
    for s in scenarios:
        output.append({
            "scenario_id": s.scenario_id,
            "title": s.title,
            "category": s.category,
            "expected_accident": s.expected_accident,
            "expected_severity": s.expected_severity,
            "expected_type": s.expected_type,
            "description": s.description,
            "location_name": s.location_name,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "frame_count": len(s.frames),
        })
    return output


@router.post("/analyze-benchmark/{scenario_id}")
def analyze_benchmark_scenario(
    scenario_id: str,
    create_incident_record: bool = Query(True, description="Whether to automatically create an incident in DB"),
    db: Session = Depends(get_db),
):
    """
    Executes AI Computer Vision & Physics inference on a benchmark scenario.
    Returns detection metrics, explainability signals, and created incident ID.
    """
    scenarios = get_benchmark_scenarios()
    scenario = next((s for s in scenarios if s.scenario_id == scenario_id), None)
    if not scenario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario '{scenario_id}' not found")

    inference_res = detector_engine.evaluate_benchmark_scenario(scenario_id)
    if not inference_res:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Inference failed")

    created_incident = None
    if create_incident_record and inference_res.accident_detected:
        signals_data = [
            {
                "category": s.category,
                "title": s.title,
                "description": s.description,
                "impact_weight": s.impact_weight,
                "value": s.value,
            }
            for s in inference_res.explainability.signals
        ]

        created_incident = IncidentService.create_incident(
            db=db,
            title=f"AI Alert: {scenario.title}",
            severity=inference_res.severity.level.value,
            severity_code=inference_res.severity.level_code,
            confidence_score=inference_res.confidence_score,
            accident_type=inference_res.accident_type,
            latitude=scenario.latitude,
            longitude=scenario.longitude,
            address=scenario.location_name,
            landmark="Real-time CCTV Feed",
            camera_id=f"CAM-AI-{scenario.category[:4].upper()}-01",
            vehicles_involved=len(inference_res.key_frame_boxes) or 2,
            explainability_summary=inference_res.explainability.summary,
            explainability_signals=signals_data,
            is_simulated=True,
        )

    return {
        "scenario_id": scenario.scenario_id,
        "title": scenario.title,
        "accident_detected": inference_res.accident_detected,
        "confidence_score": inference_res.confidence_score,
        "accident_type": inference_res.accident_type,
        "severity": {
            "level": inference_res.severity.level.value,
            "level_code": inference_res.severity.level_code,
            "confidence": inference_res.severity.confidence,
            "estimated_speed_kmh": inference_res.severity.estimated_impact_speed_kmh,
            "vulnerable_user_involved": inference_res.severity.vulnerable_user_involved,
            "rollover_detected": inference_res.severity.rollover_detected,
            "reasoning_factors": inference_res.severity.reasoning_factors,
            "disclaimer": inference_res.severity.disclaimer,
        },
        "verification": {
            "is_verified": inference_res.verification.is_verified,
            "stage": inference_res.verification.verification_stage,
            "matched_frames": inference_res.verification.consecutive_frames_matched,
            "reasons": inference_res.verification.reasons,
            "suppressed_signals": inference_res.verification.suppressed_signals,
        },
        "fusion": {
            "fused_confidence": inference_res.fusion.fused_confidence,
            "cv_confidence": inference_res.fusion.cv_confidence,
            "sensor_confidence": inference_res.fusion.sensor_confidence,
            "corroboration_source": inference_res.fusion.corroboration_source,
            "is_corroborated": inference_res.fusion.is_corroborated,
            "sensor_signals": inference_res.fusion.sensor_signals,
        },
        "explainability": {
            "summary": inference_res.explainability.summary,
            "confidence_percent": inference_res.explainability.confidence_score_percent,
            "confidence_level": inference_res.explainability.confidence_level,
            "action_recommended": inference_res.explainability.action_recommended,
            "signals": [
                {
                    "category": s.category,
                    "title": s.title,
                    "description": s.description,
                    "impact_weight": s.impact_weight,
                    "value": s.value,
                }
                for s in inference_res.explainability.signals
            ],
            "involved_entities": inference_res.explainability.involved_entities,
            "evidence_highlights": inference_res.explainability.evidence_highlights,
        },
        "inference_time_ms": inference_res.inference_time_ms,
        "created_incident_id": created_incident.id if created_incident else None,
    }
