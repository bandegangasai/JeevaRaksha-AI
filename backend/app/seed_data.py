"""
Realistic Seed Data Generator for JeevaRaksha AI.
Populates standard demonstration users, emergency facilities, threshold configs, and initial incidents.
"""

from datetime import datetime, timedelta
import json
from sqlalchemy.orm import Session

from .models.user import User, UserRole
from .models.contact import EmergencyContact
from .models.facility import NearbyFacility, FacilityType
from .models.incident import Incident, IncidentStatus
from .models.audit import AuditLog
from .models.config_model import SystemThresholdConfig
from .services.auth_service import get_password_hash


def seed_database(db: Session):
    """Populates seed data if database is uninitialized."""

    # 1. System Config
    if not db.query(SystemThresholdConfig).first():
        cfg = SystemThresholdConfig(
            config_name="default",
            confidence_threshold_low=0.40,
            confidence_threshold_medium=0.65,
            confidence_threshold_high=0.85,
            temporal_verification_frames=6,
            auto_dispatch_enabled=True,
            video_retention_days=30,
        )
        db.add(cfg)

    # 2. Demonstration Users (Admin, Operator, Citizen)
    admin = db.query(User).filter(User.email == "admin@jeevaraksha.ai").first()
    if not admin:
        admin = User(
            email="admin@jeevaraksha.ai",
            hashed_password=get_password_hash("admin123"),
            full_name="Dr. Rajesh Varma (Chief Safety Officer)",
            role=UserRole.ADMIN,
            phone_number="+91 98450 11223",
            blood_group="B+",
            emergency_notes="Admin Staff ID: AGY-ADM-01",
        )
        db.add(admin)

    operator = db.query(User).filter(User.email == "operator@jeevaraksha.ai").first()
    if not operator:
        operator = User(
            email="operator@jeevaraksha.ai",
            hashed_password=get_password_hash("operator123"),
            full_name="Priya Sharma (EOC Senior Dispatcher)",
            role=UserRole.OPERATOR,
            phone_number="+91 98450 44556",
            blood_group="A+",
            emergency_notes="Control Room Dispatch Station 4",
        )
        db.add(operator)

    citizen = db.query(User).filter(User.email == "citizen@jeevaraksha.ai").first()
    if not citizen:
        citizen = User(
            email="citizen@jeevaraksha.ai",
            hashed_password=get_password_hash("citizen123"),
            full_name="Amit Patel",
            role=UserRole.CITIZEN,
            phone_number="+91 98765 43210",
            blood_group="O+",
            emergency_notes="Asthmatic; carries emergency inhaler. No medication allergies.",
        )
        db.add(citizen)
        db.flush()

        # Add contacts for citizen
        c1 = EmergencyContact(
            user_id=citizen.id,
            name="Anjali Patel (Spouse)",
            relationship_type="Spouse",
            phone_number="+91 98765 00111",
            email="anjali.patel@example.com",
            is_primary=True,
            notify_sms=True,
            notify_email=True,
        )
        c2 = EmergencyContact(
            user_id=citizen.id,
            name="Ramesh Patel (Father)",
            relationship_type="Parent",
            phone_number="+91 98765 00222",
            email="ramesh.patel@example.com",
            is_primary=False,
            notify_sms=True,
            notify_email=False,
        )
        db.add_all([c1, c2])

    # 3. Emergency Facilities (Hospitals, Police, Fire)
    if db.query(NearbyFacility).count() == 0:
        facilities = [
            NearbyFacility(
                name="Victoria Hospital Trauma Care & Emergency Centre",
                facility_type=FacilityType.HOSPITAL,
                latitude=12.9642,
                longitude=77.5753,
                address="Fort Road, Kalasipalyam, Bengaluru, Karnataka 560002",
                phone="+91 80 2670 1150",
                available_units=8,
                trauma_care_level="Level 1 Tertiary Trauma Center",
            ),
            NearbyFacility(
                name="Manipal Hospital — Critical Care Department",
                facility_type=FacilityType.HOSPITAL,
                latitude=12.9584,
                longitude=77.6489,
                address="98, HAL Old Airport Rd, Kodihalli, Bengaluru, Karnataka 560017",
                phone="+91 80 2502 4444",
                available_units=6,
                trauma_care_level="Level 1 Advanced Trauma & Stroke Center",
            ),
            NearbyFacility(
                name="St. John's Medical College & Emergency Wing",
                facility_type=FacilityType.HOSPITAL,
                latitude=12.9345,
                longitude=77.6200,
                address="Sarjapur - Marathahalli Rd, Koramangala, Bengaluru, Karnataka 560034",
                phone="+91 80 2206 5000",
                available_units=10,
                trauma_care_level="Level 1 Dedicated Trauma Center",
            ),
            NearbyFacility(
                name="Apollo Hospitals Bannerghatta Road",
                facility_type=FacilityType.HOSPITAL,
                latitude=12.8948,
                longitude=77.5986,
                address="154/11, Opp. IIM-B, Bannerghatta Rd, Bengaluru 560076",
                phone="+91 80 2630 4050",
                available_units=5,
                trauma_care_level="Level 2 Multi-Speciality Emergency",
            ),
            NearbyFacility(
                name="Traffic Management Centre (BTP Control Room)",
                facility_type=FacilityType.POLICE,
                latitude=12.9774,
                longitude=77.5898,
                address="5, Infantry Rd, Tasker Town, Bengaluru, Karnataka 560001",
                phone="112",
                available_units=15,
                trauma_care_level="Central Traffic Command & Interceptor Division",
            ),
            NearbyFacility(
                name="South East Division Traffic Police Station (Madiwala)",
                facility_type=FacilityType.POLICE,
                latitude=12.9226,
                longitude=77.6174,
                address="Hosur Main Rd, Madiwala, Bengaluru, Karnataka 560068",
                phone="+91 80 2294 3462",
                available_units=6,
                trauma_care_level="Highway Interceptor & Patrol Depot",
            ),
            NearbyFacility(
                name="Central Fire & Emergency Services Station",
                facility_type=FacilityType.FIRE_STATION,
                latitude=12.9719,
                longitude=77.5857,
                address="Sheshadri Rd, Gandhi Nagar, Bengaluru, Karnataka 560009",
                phone="101",
                available_units=4,
                trauma_care_level="Heavy Hydraulic Rescue & Hazardous Extraction Unit",
            ),
        ]
        db.add_all(facilities)

    # 4. Realistic Demonstration Incidents with Full Audit History
    if db.query(Incident).count() == 0:
        now = datetime.utcnow()

        # Incident 1: Active Critical Incident (Silk Board / Hosur Road)
        sig1 = [
            {"category": "GEOMETRY", "title": "Multi-Entity Zone Intersection", "description": "Car and Motorcycle bounding boxes intersected on wet asphalt", "impact_weight": "HIGH", "value": "2 entities"},
            {"category": "KINEMATICS", "title": "Motorcycle Tilt 72°", "description": "Aspect ratio shifted indicating two-wheeler fall and skid", "impact_weight": "HIGH", "value": "Fallen 2-Wheeler"},
            {"category": "TEMPORAL", "title": "Multi-Frame Persistence", "description": "Kinematic anomaly sustained over 8 consecutive frames", "impact_weight": "HIGH", "value": "8 frames"},
        ]
        inc1 = Incident(
            title="Motorcycle Skid & Side-Impact Collision",
            timestamp=now - timedelta(minutes=14),
            status=IncidentStatus.CONFIRMED,
            severity="Level 3 — Severe",
            severity_code=3,
            confidence_score=0.92,
            accident_type="Motorcycle Crash / Skid",
            latitude=12.9176,
            longitude=77.6238,
            address="Hosur Road (Under Silk Board Flyover), Bengaluru",
            landmark="Silk Board Junction Traffic Signal 3",
            camera_id="CAM-BLR-SB-03",
            vehicles_involved=2,
            explainability_summary="Potential Motorcycle Crash detected with 92.0% confidence. Validated via 3 multi-modal indicators.",
            explainability_signals=json.dumps(sig1),
            is_simulated=True,
            assigned_hospital="St. John's Medical College & Emergency Wing (1.8 km)",
            assigned_police_unit="South East Division Traffic Police Station (Madiwala)",
            response_eta_minutes=5,
        )
        db.add(inc1)
        db.flush()

        db.add_all([
            AuditLog(
                incident_id=inc1.id,
                action="INCIDENT_DETECTED",
                previous_state=None,
                new_state="VERIFYING",
                reasoning="CCTV AI Pipeline detected sudden two-wheeler trajectory deviation and aspect ratio flip.",
                user_email="SYSTEM_AI_ENGINE",
                user_role="SYSTEM",
                timestamp=now - timedelta(minutes=14),
            ),
            AuditLog(
                incident_id=inc1.id,
                action="STATUS_TRANSITION_CONFIRMED",
                previous_state="VERIFYING",
                new_state="CONFIRMED",
                reasoning="Operator Priya Sharma verified video stream. Motorcycle rider down, ambulance dispatched.",
                user_email="operator@jeevaraksha.ai",
                user_role="OPERATOR",
                timestamp=now - timedelta(minutes=11),
            ),
        ])

        # Incident 2: Responding Multi-Vehicle Collision (Marathahalli ORR)
        sig2 = [
            {"category": "GEOMETRY", "title": "High-Speed Kinetic Collision", "description": "Bounding box overlap with rapid deceleration (-19.4 m/s²)", "impact_weight": "HIGH", "value": "3 vehicles"},
            {"category": "SEVERITY", "title": "Level 4 Critical Assessment", "description": "Commercial truck involved in dual car pileup", "impact_weight": "HIGH", "value": "Heavy Vehicle"},
        ]
        inc2 = Incident(
            title="Highway 3-Vehicle Pileup (Outer Ring Road)",
            timestamp=now - timedelta(minutes=38),
            status=IncidentStatus.RESPONDING,
            severity="Level 4 — Critical",
            severity_code=4,
            confidence_score=0.96,
            accident_type="Multi-Vehicle Highway Pileup",
            latitude=12.9568,
            longitude=77.7011,
            address="Outer Ring Road (Near Marathahalli Bridge), Bengaluru",
            landmark="ORR Service Road Median",
            camera_id="CAM-BLR-ORR-12",
            vehicles_involved=3,
            explainability_summary="Level 4 Critical collision detected with 96.0% confidence. Heavy transport involvement.",
            explainability_signals=json.dumps(sig2),
            is_simulated=True,
            assigned_hospital="Manipal Hospital — Critical Care Department (4.2 km)",
            assigned_police_unit="Traffic Management Centre (BTP Control Room)",
            response_eta_minutes=8,
        )
        db.add(inc2)
        db.flush()

        db.add_all([
            AuditLog(
                incident_id=inc2.id,
                action="INCIDENT_DETECTED",
                previous_state=None,
                new_state="CONFIRMED",
                reasoning="High-confidence (96%) multi-vehicle kinetic shockwave auto-confirmed.",
                user_email="SYSTEM_AI_ENGINE",
                user_role="SYSTEM",
                timestamp=now - timedelta(minutes=38),
            ),
            AuditLog(
                incident_id=inc2.id,
                action="STATUS_TRANSITION_RESPONDING",
                previous_state="CONFIRMED",
                new_state="RESPONDING",
                reasoning="Ambulance unit BLR-AMB-09 and hydraulic cutter unit en route to incident coordinates.",
                user_email="operator@jeevaraksha.ai",
                user_role="OPERATOR",
                timestamp=now - timedelta(minutes=32),
            ),
        ])

        # Incident 3: Resolved Incident (MG Road)
        inc3 = Incident(
            title="Urban Low-Impact Fender Contact",
            timestamp=now - timedelta(hours=3, minutes=15),
            status=IncidentStatus.RESOLVED,
            severity="Level 1 — Minor",
            severity_code=1,
            confidence_score=0.74,
            accident_type="Two-Vehicle Collision",
            latitude=12.9752,
            longitude=77.6083,
            address="MG Road & Brigade Road Junction, Bengaluru",
            landmark="Brigade Road Traffic Signal",
            camera_id="CAM-BLR-MGB-01",
            vehicles_involved=2,
            explainability_summary="Low speed bumper contact (speed ~12 km/h). No injuries reported.",
            explainability_signals=json.dumps([]),
            is_simulated=True,
            assigned_hospital="Victoria Hospital Trauma Care",
            assigned_police_unit="Traffic Management Centre",
            response_eta_minutes=4,
        )
        db.add(inc3)
        db.flush()

        db.add(
            AuditLog(
                incident_id=inc3.id,
                action="STATUS_TRANSITION_RESOLVED",
                previous_state="RESPONDING",
                new_state="RESOLVED",
                reasoning="Traffic police cleared vehicles to side lane. Normal traffic flow restored.",
                user_email="operator@jeevaraksha.ai",
                user_role="OPERATOR",
                timestamp=now - timedelta(hours=2, minutes=45),
            )
        )

    db.commit()
