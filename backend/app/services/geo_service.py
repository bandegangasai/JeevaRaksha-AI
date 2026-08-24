"""
Geospatial Calculations & Emergency Facility Routing Service.
"""

import math
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session

from ..models.facility import NearbyFacility, FacilityType


def calculate_haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates great-circle distance between two GPS coordinates in kilometers."""
    R = 6371.0  # Earth radius in kilometers

    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(d_lat / 2.0) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 2)


def estimate_eta_minutes(distance_km: float, speed_kmh: float = 40.0) -> int:
    """Estimates emergency response ETA in minutes given distance and traffic speed."""
    # Assuming average emergency vehicle speed of 40 km/h with siren, +2 min dispatch prep
    travel_time_hours = distance_km / max(speed_kmh, 10.0)
    minutes = round(travel_time_hours * 60.0) + 2
    return max(2, min(45, minutes))


def find_nearest_facilities(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float = 25.0,
    facility_type: Optional[str] = None,
) -> List[Tuple[NearbyFacility, float, int]]:
    """
    Finds and ranks nearest emergency facilities sorted by distance and estimated ETA.
    Returns: List of (Facility, distance_km, eta_minutes)
    """
    query = db.query(NearbyFacility)
    if facility_type:
        query = query.filter(NearbyFacility.facility_type == facility_type)
    
    facilities = query.all()
    results = []

    for fac in facilities:
        dist = calculate_haversine_distance_km(latitude, longitude, fac.latitude, fac.longitude)
        if dist <= radius_km:
            eta = estimate_eta_minutes(dist)
            results.append((fac, dist, eta))

    # Sort by closest distance
    results.sort(key=lambda item: item[1])
    return results
