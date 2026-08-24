"""
Authentication & Emergency Contacts API Endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User, UserRole
from ..models.contact import EmergencyContact
from ..schemas.auth_schemas import UserRegister, UserLogin, TokenResponse, UserOut, UserUpdateProfile
from ..schemas.contact_schemas import ContactCreate, ContactOut, ContactUpdate
from ..services.auth_service import verify_password, get_password_hash, create_access_token, get_current_user

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Registers a new citizen, operator, or administrator."""
    existing_user = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    try:
        role_enum = UserRole(payload.role.upper())
    except ValueError:
        role_enum = UserRole.CITIZEN

    user = User(
        email=payload.email.lower(),
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        role=role_enum,
        phone_number=payload.phone_number,
        blood_group=payload.blood_group,
        emergency_notes=payload.emergency_notes,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Authenticates user and returns JWT token."""
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user account")

    token = create_access_token(data={"sub": user.id, "email": user.email, "role": user.role.value})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role.value,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.get("/me", response_model=UserOut)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Returns profile of currently authenticated user."""
    return current_user


@router.put("/me", response_model=UserOut)
def update_profile(
    payload: UserUpdateProfile,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Updates user profile information (phone, blood group, emergency notes)."""
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.phone_number is not None:
        current_user.phone_number = payload.phone_number
    if payload.blood_group is not None:
        current_user.blood_group = payload.blood_group
    if payload.emergency_notes is not None:
        current_user.emergency_notes = payload.emergency_notes

    db.commit()
    db.refresh(current_user)
    return current_user


# =============================================================================
# EMERGENCY CONTACTS
# =============================================================================

@router.get("/contacts", response_model=List[ContactOut])
def get_user_emergency_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lists all emergency contacts for the authenticated user."""
    return db.query(EmergencyContact).filter(EmergencyContact.user_id == current_user.id).all()


@router.post("/contacts", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def add_emergency_contact(
    payload: ContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Adds a new emergency contact for the user."""
    # If set as primary, unmark existing primary contacts
    if payload.is_primary:
        db.query(EmergencyContact).filter(EmergencyContact.user_id == current_user.id).update({"is_primary": False})

    contact = EmergencyContact(
        user_id=current_user.id,
        name=payload.name,
        relationship_type=payload.relationship_type,
        phone_number=payload.phone_number,
        email=payload.email,
        is_primary=payload.is_primary,
        notify_sms=payload.notify_sms,
        notify_email=payload.notify_email,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_emergency_contact(
    contact_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Deletes an emergency contact."""
    contact = db.query(EmergencyContact).filter(
        EmergencyContact.id == contact_id,
        EmergencyContact.user_id == current_user.id,
    ).first()
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency contact not found")
    
    db.delete(contact)
    db.commit()
    return None
