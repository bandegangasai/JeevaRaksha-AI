"""
Unit Tests for AI Computer Vision, Physics & Sensor Fusion Pipeline.
"""

import pytest
from ai.physics_engine import PhysicsEngine, BoundingBox, TrajectoryPoint
from ai.temporal_verifier import TemporalVerifier
from ai.sensor_fusion import SensorFusionEngine, SensorTelemetryData, AccelerometerData, GyroscopeData, GPSData
from ai.severity_classifier import SeverityClassifier, SeverityLevel
from ai.explainability import ExplainabilityEngine
from ai.detector import AccidentDetector
from ai.demo_scenarios import get_benchmark_scenarios


def test_bounding_box_geometry_and_iou():
    physics = PhysicsEngine()
    box1 = BoundingBox(x=100, y=100, w=50, h=50)
    box2 = BoundingBox(x=120, y=120, w=50, h=50)
    box3 = BoundingBox(x=300, y=300, w=50, h=50)

    iou_overlap = physics.compute_iou(box1, box2)
    assert iou_overlap > 0.10, "Overlapping boxes should have positive IoU"

    iou_disjoint = physics.compute_iou(box1, box3)
    assert iou_disjoint == 0.0, "Disjoint boxes must have 0.0 IoU"


def test_motorcycle_fall_tilt_detection():
    physics = PhysicsEngine()
    # Normal upright motorcycle: w=40, h=90 (AR = 0.44)
    upright_bike = BoundingBox(x=100, y=100, w=40, h=90, class_name="motorcycle")
    is_roll, _, _ = physics.detect_rollover_or_tilt(upright_bike, [])
    assert not is_roll, "Upright motorcycle should not trigger rollover"

    # Fallen/skidded motorcycle: w=90, h=40 (AR = 2.25)
    fallen_bike = BoundingBox(x=100, y=100, w=90, h=40, class_name="motorcycle")
    is_roll, tilt_angle, _ = physics.detect_rollover_or_tilt(fallen_bike, [])
    assert is_roll, "Fallen motorcycle must trigger tilt/fall detection"
    assert tilt_angle > 45.0, "Tilt angle should be substantial"


def test_temporal_verifier_false_alarm_suppression():
    verifier = TemporalVerifier(window_size=10, min_consecutive_frames=4)

    # Simulate emergency traffic light braking: cars decelerate but maintain lane and zero overlap
    for i in range(8):
        box_lead = BoundingBox(x=300, y=200, w=100, h=60, class_name="car", track_id=1)
        box_follow = BoundingBox(x=150, y=200, w=100, h=60, class_name="car", track_id=2)
        res = verifier.add_frame(i, i * 0.1, [box_lead, box_follow])

    assert not res.is_verified, "Harsh braking without collision must be suppressed"
    assert res.verification_stage in ["FALSE_POSITIVE", "MONITORING", "UNCONFIRMED"]


def test_multi_modal_sensor_fusion():
    fusion = SensorFusionEngine()

    # Case 1: High-G crash telemetry
    telemetry = SensorTelemetryData(
        device_id="TEST-DEV-01",
        timestamp=100.0,
        accelerometer=AccelerometerData(x=4.0 * 9.81, y=3.0 * 9.81, z=5.0 * 9.81),  # ~7.0g
        gyroscope=GyroscopeData(pitch_rate=30.0, roll_rate=180.0, yaw_rate=50.0),
        gps=GPSData(latitude=12.97, longitude=77.59, speed_kmh=0.0),
        airbag_deployed=True,
        impact_sensor_flag=True,
    )

    fused_res = fusion.fuse(cv_confidence=0.88, sensor_telemetry=telemetry)
    assert fused_res.is_corroborated, "Fused result with strong CV and sensor should be corroborated"
    assert fused_res.fused_confidence >= 0.90
    assert fused_res.corroboration_source == "CV_AND_SENSOR_FUSED"


def test_severity_classification_levels():
    classifier = SeverityClassifier()

    # Minor low-speed incident
    box_car = BoundingBox(x=10, y=10, w=80, h=50, class_name="car")
    res_minor = classifier.classify(boxes=[box_car], max_deceleration_ms2=2.0, max_speed_kmh=12.0)
    assert res_minor.level_code <= 2

    # Critical multi-vehicle crash with heavy transport & rollover
    box_truck = BoundingBox(x=10, y=10, w=150, h=90, class_name="truck")
    box_bike = BoundingBox(x=100, y=100, w=90, h=40, class_name="motorcycle")
    res_crit = classifier.classify(
        boxes=[box_truck, box_bike, box_car],
        max_deceleration_ms2=22.0,
        rollover_flag=True,
        g_force_peak=6.5,
        max_speed_kmh=80.0,
    )
    assert res_crit.level == SeverityLevel.LEVEL_4_CRITICAL
    assert res_crit.level_code == 4
    assert res_crit.vulnerable_user_involved is True


def test_explainability_report_generation():
    engine = ExplainabilityEngine()
    boxes = [
        BoundingBox(x=100, y=100, w=80, h=50, class_name="car", track_id=1),
        BoundingBox(x=120, y=110, w=50, h=90, class_name="motorcycle", track_id=2),
    ]
    report = engine.generate_report(boxes=boxes, accident_type="Motorcycle Collision")
    assert report.confidence_score_percent > 0.0
    assert len(report.signals) >= 1
    assert "Car (#1)" in report.involved_entities[0]
