"""
Audit Service for recording immutable lifecycle events and user actions.
"""

from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..models.audit import AuditLog
from ..models.user import User


class AuditService:
    @staticmethod
    def record_action(
        db: Session,
        incident_id: str,
        action: str,
        previous_state: Optional[str] = None,
        new_state: Optional[str] = None,
        reasoning: Optional[str] = None,
        user: Optional[User] = None,
        ip_address: str = "127.0.0.1",
    ) -> AuditLog:
        """Records an immutable audit event."""
        log = AuditLog(
            incident_id=incident_id,
            user_id=user.id if user else None,
            user_email=user.email if user else "SYSTEM_AI_ENGINE",
            user_role=user.role.value if (user and hasattr(user.role, "value")) else ("SYSTEM" if not user else str(user.role)),
            action=action,
            previous_state=previous_state,
            new_state=new_state,
            reasoning=reasoning,
            ip_address=ip_address,
            timestamp=datetime.utcnow(),
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log
