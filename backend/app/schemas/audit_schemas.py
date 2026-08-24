"""
Audit Log Schemas.
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class AuditLogOut(BaseModel):
    id: str
    incident_id: str
    user_id: Optional[str] = None
    user_email: Optional[str] = "SYSTEM_AI_ENGINE"
    user_role: Optional[str] = "SYSTEM"
    action: str
    previous_state: Optional[str] = None
    new_state: Optional[str] = None
    reasoning: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)
