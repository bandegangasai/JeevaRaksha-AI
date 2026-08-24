"""
Incident Lifecycle & Management Service.
Handles state machine transitions, nearest hospital assignment, and automatic dispatch.
"""

from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
import json
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from ..models.incident import Incident, IncidentStatus
from ..models.user import User
from ..models.contact import EmergencyContact
from ..models.facility import NearbyFacility, FacilityType
from .geo_service import find_nearest_facilities
from .notification_service import NotificationService
from .audit_service import AuditService


class IncidentService:

    @staticmethod
    def create_incident(
        db: Session,
        title: str,
        severity: str,
        severity_code: int,
        confidence_score: float,
        accident_type: str,
        latitude: float,
        longitude: float,
        address: str,
        landmark: Optional[str] = None,
        camera_id: Optional[str] = "CAM-01",
        vehicles_involved: int = 2,
        evidence_media_url: Optional[str] = None,
        explainability_summary: Optional[str] = None,
        explainability_signals: Optional[List[Dict[str, Any]]] = None,
        is_simulated: bool = True,
        reporter: Optional[User] = None,
        auto_dispatch: bool = True,
    ) -> Incident:
        """Creates a new incident record, assigns closest hospital & police station, and triggers alert dispatch."""
        
        # 1. Look up nearest facilities
        nearest_hospitals = find_nearest_facilities(db, latitude, longitude, radius_km=30.0, facility_type=FacilityType.HOSPITAL.value)
        nearest_police = find_nearest_facilities(db, latitude, longitude, radius_km=30.0, facility_type=FacilityType.POLICE.value)

        assigned_hospital = f"{nearest_hospitals[0][0].name} ({nearest_hospitals[0][1]} km)" if nearest_hospitals else "Apollo Emergency Center"
        assigned_police = f"{nearest_police[0][0].name} ({nearest_police[0][1]} km)" if nearest_police else "Traffic Police Station"
        eta_minutes = nearest_hospitals[0][2] if nearest_hospitals else 8

        # 2. Initial state: High confidence auto-confirms or verifies
        if confidence_score >= 0.80 and severity_code >= 3:
            initial_status = IncidentStatus.CONFIRMED
        elif confidence_score >= 0.60:
            initial_status = IncidentStatus.VERIFYING
        else:
            initial_status = IncidentStatus.DETECTED

        signals_json_str = json.dumps(explainability_signals) if explainability_signals else None

        incident = Incident(
            title=title,
            timestamp=datetime.utcnow(),
            status=initial_status,
            severity=severity,
            severity_code=severity_code,
            confidence_score=confidence_score,
            accident_type=accident_type,
            latitude=latitude,
            longitude=longitude,
            address=address,
            landmark=landmark,
            camera_id=camera_id,
            vehicles_involved=vehicles_involved,
            evidence_media_url=evidence_media_url,
            explainability_summary=explainability_summary,
            explainability_signals=signals_json_str,
            is_simulated=is_simulated,
            reporter_id=reporter.id if reporter else None,
            assigned_hospital=assigned_hospital,
            assigned_police_unit=assigned_police,
            response_eta_minutes=eta_minutes,
        )

        db.add(incident)
        db.commit()
        db.refresh(incident)

        # 3. Create initial immutable audit log
        AuditService.record_action(
            db=db,
            incident_id=incident.id,
            action="INCIDENT_DETECTED",
            previous_state=None,
            new_state=initial_status.value,
            reasoning=f"AI Detection engine triggered incident with {confidence_score*100:.1f}% confidence ({severity}).",
            user=reporter,
        )

        # 4. Dispatch emergency notifications if auto_dispatch enabled or confirmed
        contacts = []
        if reporter and reporter.contacts:
            contacts = reporter.contacts

        if auto_dispatch:
            NotificationService.dispatch_incident_alerts(
                db=db,
                incident=incident,
                emergency_contacts=contacts,
                operator_alert=True,
            )

        return incident

    @staticmethod
    def update_incident_status(
        db: Session,
        incident_id: str,
        new_status_str: str,
        user: User,
        reasoning: Optional[str] = None,
        assigned_hospital: Optional[str] = None,
        assigned_police_unit: Optional[str] = None,
        response_eta_minutes: Optional[int] = None,
    ) -> Incident:
        """Transitions an incident to a new state and logs audit record."""
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")

        try:
            target_status = IncidentStatus(new_status_str.upper())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status '{new_status_str}'. Valid statuses: {[s.value for s in IncidentStatus]}",
            )

        prev_status = incident.status.value if hasattr(incident.status, "value") else str(incident.status)
        incident.status = target_status

        if assigned_hospital:
            incident.assigned_hospital = assigned_hospital
        if assigned_police_unit:
            incident.assigned_police_unit = assigned_police_unit
        if response_eta_minutes is not None:
            incident.response_eta_minutes = response_eta_minutes

        incident.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(incident)

        # Record audit log
        reason_text = reasoning or f"Status transitioned from {prev_status} to {target_status.value} by operator {user.full_name} ({user.role.value})."
        AuditService.record_action(
            db=db,
            incident_id=incident.id,
            action=f"STATUS_TRANSITION_{target_status.value}",
            previous_state=prev_status,
            new_state=target_status.value,
            reasoning=reason_text,
            user=user,
        )

        return incident
