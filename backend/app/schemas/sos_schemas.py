"""
Citizen Emergency SOS Schemas.
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SOSTriggerRequest(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = "Current Live Location"
    emergency_type: str = "Manual Emergency SOS Triggered"
    medical_notes: Optional[str] = None
    blood_group: Optional[str] = None


class SOSCancelRequest(BaseModel):
    sos_incident_id: str
    cancel_reason: str = "False Alarm / Accidental Button Press"


class SOSResponse(BaseModel):
    incident_id: str
    status: str
    message: str
    cancellation_window_seconds: int
    contacts_notified_count: int
    assigned_emergency_dispatch: str
