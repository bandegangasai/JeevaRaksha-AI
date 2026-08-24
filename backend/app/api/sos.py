"""
Citizen Emergency One-Tap SOS API Endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from ..database import get_db
from ..models.user import User
from ..models.incident import Incident, IncidentStatus
from ..schemas.sos_schemas import SOSTriggerRequest, SOSCancelRequest, SOSResponse
from ..services.auth_service import get_current_user
from ..services.incident_service import IncidentService
from ..services.audit_service import AuditService

router = APIRouter()


@router.post("/trigger", response_model=SOSResponse)
def trigger_sos(
    payload: SOSTriggerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Citizen One-Tap Emergency SOS Trigger.
    Creates an emergency incident, broadcasts alerts to primary contacts, and initiates 10s cancel window.
    """
    blood_info = payload.blood_group or current_user.blood_group or "Unknown"
    notes_info = payload.medical_notes or current_user.emergency_notes or "None"

    signals = [
        {
            "category": "CITIZEN_SOS",
            "title": "Manual One-Tap SOS Activation",
            "description": f"Triggered by {current_user.full_name} ({current_user.phone_number or 'No phone'})",
            "impact_weight": "HIGH",
            "value": "Citizen SOS",
        },
        {
            "category": "MEDICAL",
            "title": "Medical Profile Attached",
            "description": f"Blood Group: {blood_info} | Notes: {notes_info}",
            "impact_weight": "MEDIUM",
            "value": blood_info,
        },
    ]

    incident = IncidentService.create_incident(
        db=db,
        title=f"Citizen SOS: {current_user.full_name}",
        severity="Level 4 — Critical",
        severity_code=4,
        confidence_score=0.99,
        accident_type="Manual Citizen SOS Emergency",
        latitude=payload.latitude,
        longitude=payload.longitude,
        address=payload.address or f"Coordinates ({payload.latitude:.4f}, {payload.longitude:.4f})",
        landmark="Citizen Mobile GPS Location",
        camera_id="CITIZEN-APP-SOS",
        vehicles_involved=1,
        explainability_summary=f"Citizen {current_user.full_name} activated emergency SOS button. Medical info: {blood_info}.",
        explainability_signals=signals,
        is_simulated=True,
        reporter=current_user,
        auto_dispatch=True,
    )

    contacts_count = len(current_user.contacts) if current_user.contacts else 0

    return SOSResponse(
        incident_id=incident.id,
        status="EMERGENCY_DISPATCH_TRIGGERED",
        message="Emergency SOS received. Dispatch units notified and emergency contacts alerted.",
        cancellation_window_seconds=10,
        contacts_notified_count=contacts_count,
        assigned_emergency_dispatch=incident.assigned_hospital or "City Emergency Trauma Center",
    )


@router.post("/cancel")
def cancel_sos(
    payload: SOSCancelRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Cancels an active SOS emergency during or after the countdown window.
    Records cancellation reason in immutable audit trail and updates incident status.
    """
    incident = db.query(Incident).filter(Incident.id == payload.sos_incident_id).first()
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="SOS Incident not found")

    # Authorize: only reporter or operator/admin can cancel
    if incident.reporter_id != current_user.id and current_user.role.value not in ["OPERATOR", "ADMIN"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to cancel this SOS")

    prev_status = incident.status.value if hasattr(incident.status, "value") else str(incident.status)
    incident.status = IncidentStatus.FALSE_ALARM
    incident.updated_at = datetime.utcnow()
    db.commit()

    AuditService.record_action(
        db=db,
        incident_id=incident.id,
        action="SOS_CANCELLED_BY_USER",
        previous_state=prev_status,
        new_state="FALSE_ALARM",
        reasoning=f"SOS cancelled by user {current_user.full_name}. Reason: {payload.cancel_reason}",
        user=current_user,
    )

    return {
        "status": "SOS_CANCELLED",
        "incident_id": incident.id,
        "message": "Emergency SOS successfully cancelled. Stand-down notification logged.",
    }
