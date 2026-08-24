"""
Emergency Notification Dispatch Log Model.
"""

from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from ..database import Base


class NotificationLog(Base):
    __tablename__ = "notification_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id = Column(String(36), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    channel = Column(String(64), nullable=False)  # "SMS", "EMAIL", "WEBHOOK", "OPERATOR_CONSOLE"
    recipient = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(64), default="SIMULATED_SENT")  # "SIMULATED_SENT", "DELIVERED", "FAILED"
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    incident = relationship("Incident", back_populates="notifications")
