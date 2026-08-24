"""
Nearby Emergency Facility Model (Hospitals, Police, Fire, Ambulance Depots).
"""

from sqlalchemy import Column, String, Float, Integer, Enum as SQLEnum
from datetime import datetime
import uuid
import enum

from ..database import Base


class FacilityType(str, enum.Enum):
    HOSPITAL = "HOSPITAL"
    POLICE = "POLICE"
    FIRE_STATION = "FIRE_STATION"
    AMBULANCE_BASE = "AMBULANCE_BASE"


class NearbyFacility(Base):
    __tablename__ = "nearby_facilities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    facility_type = Column(SQLEnum(FacilityType), nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(512), nullable=False)
    phone = Column(String(32), nullable=False)
    available_units = Column(Integer, default=5)
    trauma_care_level = Column(String(64), nullable=True, default="Level 1 Trauma Center")
