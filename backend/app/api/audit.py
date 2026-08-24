"""
Audit Trail API Endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.audit import AuditLog
from ..schemas.audit_schemas import AuditLogOut

router = APIRouter()


@router.get("/logs", response_model=List[AuditLogOut])
def list_audit_logs(
    incident_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Lists tamper-evident immutable audit logs with optional incident filtering."""
    query = db.query(AuditLog)
    if incident_id:
        query = query.filter(AuditLog.incident_id == incident_id)
    return query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()


@router.get("/incident/{incident_id}", response_model=List[AuditLogOut])
def get_incident_audit_trail(incident_id: str, db: Session = Depends(get_db)):
    """Retrieves full chronological audit timeline for a specific incident."""
    return db.query(AuditLog).filter(AuditLog.incident_id == incident_id).order_by(AuditLog.timestamp.asc()).all()
