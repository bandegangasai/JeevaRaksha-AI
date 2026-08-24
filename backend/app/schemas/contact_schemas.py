"""
Emergency Contact Pydantic Schemas.
"""

from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


class ContactCreate(BaseModel):
    name: str
    relationship_type: str = "Family"
    phone_number: str
    email: Optional[EmailStr] = None
    is_primary: bool = False
    notify_sms: bool = True
    notify_email: bool = True


class ContactUpdate(BaseModel):
    name: Optional[str] = None
    relationship_type: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    is_primary: Optional[bool] = None
    notify_sms: Optional[bool] = None
    notify_email: Optional[bool] = None


class ContactOut(BaseModel):
    id: str
    user_id: str
    name: str
    relationship_type: str
    phone_number: str
    email: Optional[str] = None
    is_primary: bool
    notify_sms: bool
    notify_email: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
