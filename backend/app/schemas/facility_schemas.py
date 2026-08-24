"""
Emergency Facility Schemas.
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional


class FacilityOut(BaseModel):
    id: str
    name: str
    facility_type: str
    latitude: float
    longitude: float
    address: str
    phone: str
    available_units: int
    trauma_care_level: Optional[str] = None
    distance_km: Optional[float] = None
    estimated_eta_minutes: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class NearbyQuery(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 15.0
    facility_type: Optional[str] = None
