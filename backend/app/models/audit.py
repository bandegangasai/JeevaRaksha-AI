"""
Immutable-Style Audit Log Model.
Records all lifecycle transitions, operator actions, verification decisions, and alert dispatches.
"""

from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from ..database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id = Column(String(36), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), nullable=True)  # Null if system AI action
    user_email = Column(String(255), nullable=True, default="SYSTEM_AI_ENGINE")
    user_role = Column(String(64), nullable=True, default="SYSTEM")
    action = Column(String(128), nullable=False)  # "DETECTED", "VERIFIED", "DISPATCHED", "RESOLVED", etc.
    previous_state = Column(String(64), nullable=True)
    new_state = Column(String(64), nullable=True)
    reasoning = Column(Text, nullable=True)
    ip_address = Column(String(64), nullable=True, default="127.0.0.1")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    # Relationships
    incident = relationship("Incident", back_populates="audit_logs")
