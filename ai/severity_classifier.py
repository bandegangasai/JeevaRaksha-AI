"""
AI Severity Classification Engine.
Estimates incident impact severity across 4 standardized tiers with explainable factors.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional
from .physics_engine import BoundingBox, TrajectoryPoint


class SeverityLevel(str, Enum):
    LEVEL_1_MINOR = "Level 1 — Minor"
    LEVEL_2_MODERATE = "Level 2 — Moderate"
    LEVEL_3_SEVERE = "Level 3 — Severe"
    LEVEL_4_CRITICAL = "Level 4 — Critical"


@dataclass
class SeverityAssessment:
    level: SeverityLevel
    level_code: int  # 1, 2, 3, 4
    confidence: float
    estimated_impact_speed_kmh: float
    vulnerable_user_involved: bool  # pedestrian, 2-wheeler, auto-rickshaw
    rollover_detected: bool
    multi_vehicle_count: int
    reasoning_factors: List[str]
    disclaimer: str = (
        "AI Estimate: Severity assessment is based on kinematic computer-vision and telemetry models. "
        "It does not replace certified on-scene medical triage."
    )


class SeverityClassifier:
    """
    Evaluates kinematic indicators, vehicle classes, rollover geometries,
    and impact forces to assign an incident severity level.
    """

    VEHICLE_MASS_APPROX = {
        "pedestrian": 80.0,
        "bicycle": 95.0,
        "motorcycle": 220.0,
        "bike": 220.0,
        "two_wheeler": 220.0,
        "auto": 450.0,
        "auto_rickshaw": 450.0,
        "car": 1400.0,
        "suv": 1900.0,
        "bus": 11000.0,
        "truck": 16000.0,
        "vehicle": 1400.0,
    }

    def __init__(self):
        pass

    def estimate_kinetic_energy(self, vehicle_class: str, speed_ms: float) -> float:
        """Calculates kinetic energy approximation E = 0.5 * m * v^2 in Joules."""
        mass = self.VEHICLE_MASS_APPROX.get(vehicle_class.lower(), 1400.0)
        return 0.5 * mass * (speed_ms ** 2)

    def classify(
        self,
        boxes: List[BoundingBox],
        trajectories: Optional[Dict[int, List[TrajectoryPoint]]] = None,
        max_deceleration_ms2: float = 0.0,
        rollover_flag: bool = False,
        g_force_peak: Optional[float] = None,
        max_speed_kmh: Optional[float] = None,
    ) -> SeverityAssessment:
        """
        Classifies incident severity using visual bounding boxes, vehicle types,
        kinematic speeds/decelerations, and optional IMU telemetry.
        """
        reasons = []
        severity_score = 0.0  # 0 to 100 scale

        # 1. Inspect involved vehicle classes
        classes = [b.class_name.lower() for b in boxes]
        num_vehicles = len(boxes)

        vulnerable_classes = {"pedestrian", "bicycle", "motorcycle", "bike", "two_wheeler", "auto", "auto_rickshaw"}
        has_vulnerable = any(c in vulnerable_classes for c in classes)
        has_heavy = any(c in {"bus", "truck"} for c in classes)

        if has_vulnerable:
            severity_score += 25.0
            reasons.append("Vulnerable road user involved (motorcycle / auto-rickshaw / pedestrian)")

        if has_heavy:
            severity_score += 20.0
            reasons.append("Heavy commercial transport vehicle (Bus / Heavy Truck) involved")

        if num_vehicles >= 3:
            severity_score += 20.0
            reasons.append(f"Multiple vehicles involved in collision zone ({num_vehicles} units)")
        elif num_vehicles == 2:
            severity_score += 10.0

        # 2. Kinematics & Deceleration
        if max_speed_kmh is not None:
            est_speed_kmh = max_speed_kmh
        else:
            # Approximate from deceleration or default moderate speed
            est_speed_kmh = max_deceleration_ms2 * 3.6 if max_deceleration_ms2 > 0 else 35.0

        if est_speed_kmh > 70.0:
            severity_score += 30.0
            reasons.append(f"High pre-impact velocity detected (~{est_speed_kmh:.1f} km/h)")
        elif est_speed_kmh > 40.0:
            severity_score += 15.0
            reasons.append(f"Moderate-to-high velocity (~{est_speed_kmh:.1f} km/h)")

        if max_deceleration_ms2 > 18.0:
            severity_score += 25.0
            reasons.append(f"Catastrophic deceleration shockwave (-{max_deceleration_ms2:.1f} m/s²)")
        elif max_deceleration_ms2 > 10.0:
            severity_score += 15.0
            reasons.append(f"Severe deceleration gradient (-{max_deceleration_ms2:.1f} m/s²)")

        # 3. Rollover / Inversion
        if rollover_flag:
            severity_score += 35.0
            reasons.append("Vehicle rollover / abnormal inversion geometry confirmed")

        # 4. G-Force Sensor Spike
        if g_force_peak is not None:
            if g_force_peak >= 6.0:
                severity_score += 35.0
                reasons.append(f"Extreme sensor G-Force spike ({g_force_peak:.1f}g)")
            elif g_force_peak >= 3.5:
                severity_score += 20.0
                reasons.append(f"Substantial sensor G-Force ({g_force_peak:.1f}g)")

        # Map total severity_score to 4 levels
        if severity_score >= 65.0:
            level = SeverityLevel.LEVEL_4_CRITICAL
            level_code = 4
            conf = min(0.98, 0.75 + (severity_score - 65.0) * 0.006)
        elif severity_score >= 45.0:
            level = SeverityLevel.LEVEL_3_SEVERE
            level_code = 3
            conf = min(0.95, 0.70 + (severity_score - 45.0) * 0.01)
        elif severity_score >= 25.0:
            level = SeverityLevel.LEVEL_2_MODERATE
            level_code = 2
            conf = min(0.90, 0.65 + (severity_score - 25.0) * 0.01)
        else:
            level = SeverityLevel.LEVEL_1_MINOR
            level_code = 1
            conf = 0.85
            reasons.append("Low-impact minor incident signature")

        return SeverityAssessment(
            level=level,
            level_code=level_code,
            confidence=round(conf, 3),
            estimated_impact_speed_kmh=round(est_speed_kmh, 1),
            vulnerable_user_involved=has_vulnerable,
            rollover_detected=rollover_flag,
            multi_vehicle_count=num_vehicles,
            reasoning_factors=reasons,
        )
