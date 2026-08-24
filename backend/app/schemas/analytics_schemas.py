"""
Accident Hotspots & Analytics Schemas.
"""

from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class HotspotCluster(BaseModel):
    id: str
    location_name: str
    latitude: float
    longitude: float
    incident_count: int
    severity_index: float  # Weighted severity score
    primary_risk_factor: str  # "Vulnerable 2-Wheelers", "Night Blindspot", "High-Speed Merge"
    road_type: str  # "Expressway", "Arterial Ring Road", "Intersection", "Rural Highway"


class TemporalAnalytics(BaseModel):
    hour_of_day: int
    incident_count: int
    peak_severity: str


class SeverityBreakdown(BaseModel):
    level: str
    count: int
    percentage: float


class AnalyticsSummaryResponse(BaseModel):
    total_incidents_logged: int
    active_critical_emergencies: int
    average_response_sla_mins: float
    hotspots: List[HotspotCluster]
    hourly_distribution: List[TemporalAnalytics]
    daily_distribution: Dict[str, int]
    severity_distribution: List[SeverityBreakdown]
    vehicle_distribution: Dict[str, int]
    road_type_distribution: Dict[str, int]
    false_alarm_reduction_rate: float
