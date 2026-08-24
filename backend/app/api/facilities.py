"""
Emergency Facilities API Endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.facility import NearbyFacility, FacilityType
from ..schemas.facility_schemas import FacilityOut
from ..services.geo_service import find_nearest_facilities

router = APIRouter()


@router.get("", response_model=List[FacilityOut])
def list_all_facilities(
    facility_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Lists all emergency response centers and hospitals."""
    query = db.query(NearbyFacility)
    if facility_type:
        query = query.filter(NearbyFacility.facility_type == facility_type.upper())
    return query.all()


@router.get("/nearby", response_model=List[FacilityOut])
def get_nearby_facilities(
    latitude: float = Query(..., description="Target Latitude"),
    longitude: float = Query(..., description="Target Longitude"),
    radius_km: float = Query(30.0, ge=1.0, le=100.0),
    facility_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Finds and ranks closest emergency facilities with distance and estimated ETA."""
    ranked = find_nearest_facilities(
        db=db,
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        facility_type=facility_type.upper() if facility_type else None,
    )

    out = []
    for fac, dist, eta in ranked:
        fac_dict = {
            "id": fac.id,
            "name": fac.name,
            "facility_type": fac.facility_type.value if hasattr(fac.facility_type, "value") else str(fac.facility_type),
            "latitude": fac.latitude,
            "longitude": fac.longitude,
            "address": fac.address,
            "phone": fac.phone,
            "available_units": fac.available_units,
            "trauma_care_level": fac.trauma_care_level,
            "distance_km": dist,
            "estimated_eta_minutes": eta,
        }
        out.append(FacilityOut(**fac_dict))
    return out
