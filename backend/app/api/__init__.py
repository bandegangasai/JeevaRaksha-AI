"""
API Routers Init.
"""

from fastapi import APIRouter
from .auth import router as auth_router
from .incidents import router as incidents_router
from .detection import router as detection_router
from .sensors import router as sensors_router
from .sos import router as sos_router
from .facilities import router as facilities_router
from .analytics import router as analytics_router
from .audit import router as audit_router
from .config_api import router as config_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication & User Management"])
api_router.include_router(incidents_router, prefix="/incidents", tags=["Incident Management"])
api_router.include_router(detection_router, prefix="/detection", tags=["AI Computer Vision & Video Detection"])
api_router.include_router(sensors_router, prefix="/sensors", tags=["IoT Sensors & Telemetry Ingestion"])
api_router.include_router(sos_router, prefix="/sos", tags=["Citizen Emergency One-Tap SOS"])
api_router.include_router(facilities_router, prefix="/facilities", tags=["Nearby Emergency Facilities & Routing"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Accident Hotspots & Public Safety Analytics"])
api_router.include_router(audit_router, prefix="/audit", tags=["Immutable Audit Trail"])
api_router.include_router(config_router, prefix="/config", tags=["System Thresholds & Configuration"])
