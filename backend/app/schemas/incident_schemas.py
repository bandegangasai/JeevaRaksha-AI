"""
Incident & Detection Schemas.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


class ExplainabilitySignalSchema(BaseModel):
    category: str
    title: str
    description: str
    impact_weight: str
    value: str


class IncidentCreate(BaseModel):
    title: str
    severity: str
    severity_code: int = 1
    confidence_score: float = 0.85
    accident_type: str = "Vehicle Collision"
    latitude: float
    longitude: float
    address: str
    landmark: Optional[str] = None
    camera_id: Optional[str] = "CAM-01"
    vehicles_involved: int = 2
    evidence_media_url: Optional[str] = None
    explainability_summary: Optional[str] = None
    explainability_signals: Optional[List[Dict[str, Any]]] = None
    is_simulated: bool = True
    reporter_id: Optional[str] = None


class IncidentStatusUpdate(BaseModel):
    status: str
    reasoning: Optional[str] = None
    assigned_hospital: Optional[str] = None
    assigned_police_unit: Optional[str] = None
    response_eta_minutes: Optional[int] = None


class IncidentOut(BaseModel):
    id: str
    title: str
    timestamp: datetime
    status: str
    severity: str
    severity_code: int
    confidence_score: float
    accident_type: str
    latitude: float
    longitude: float
    address: str
    landmark: Optional[str] = None
    camera_id: Optional[str] = None
    vehicles_involved: int
    evidence_media_url: Optional[str] = None
    explainability_summary: Optional[str] = None
    explainability_signals: Optional[str] = None
    is_simulated: bool
    reporter_id: Optional[str] = None
    assigned_hospital: Optional[str] = None
    assigned_police_unit: Optional[str] = None
    response_eta_minutes: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IncidentSummaryKPIs(BaseModel):
    total_incidents: int
    active_incidents: int
    confirmed_incidents: int
    responding_incidents: int
    resolved_incidents: int
    false_alarms_suppressed: int
    average_response_time_minutes: float
    overall_detection_accuracy: float
