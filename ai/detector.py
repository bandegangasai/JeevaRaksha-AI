"""
Core Accident Detection Pipeline.
Integrates Object Tracking, Kinematics, Temporal Verification, Sensor Fusion & Explainability.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
import time

from .physics_engine import PhysicsEngine, BoundingBox, TrajectoryPoint
from .temporal_verifier import TemporalVerifier, VerificationResult
from .sensor_fusion import SensorFusionEngine, SensorTelemetryData, FusedConfidenceResult
from .severity_classifier import SeverityClassifier, SeverityAssessment, SeverityLevel
from .explainability import ExplainabilityEngine, ExplanationReport
from .demo_scenarios import BenchmarkScenario, get_benchmark_scenarios


@dataclass
class DetectionInferenceResult:
    accident_detected: bool
    confidence_score: float  # 0.0 to 1.0
    accident_type: str
    severity: SeverityAssessment
    verification: VerificationResult
    fusion: FusedConfidenceResult
    explainability: ExplanationReport
    key_frame_boxes: List[BoundingBox]
    max_iou: float
    max_deceleration_ms2: float
    inference_time_ms: float
    recommendation: str


class AccidentDetector:
    """
    Unified end-to-end detector for JeevaRaksha AI.
    Executes multi-frame computer vision analysis and sensor fusion.
    """

    def __init__(
        self,
        confidence_threshold: float = 0.65,
        temporal_window: int = 10,
        min_consecutive_frames: int = 4,
    ):
        self.confidence_threshold = confidence_threshold
        self.physics = PhysicsEngine()
        self.verifier = TemporalVerifier(
            window_size=temporal_window,
            min_consecutive_frames=min_consecutive_frames,
            physics_engine=self.physics,
        )
        self.fusion_engine = SensorFusionEngine()
        self.severity_classifier = SeverityClassifier()
        self.explainability_engine = ExplainabilityEngine()

    def process_frames(
        self,
        frame_sequence: List[Tuple[int, float, List[BoundingBox]]],
        telemetry: Optional[SensorTelemetryData] = None,
        prev_telemetry: Optional[SensorTelemetryData] = None,
    ) -> DetectionInferenceResult:
        """
        Processes a sequential list of (frame_idx, timestamp_s, list_of_boxes)
        and optional IoT telemetry.
        """
        t_start = time.perf_counter()
        self.verifier.reset()

        last_verification = None
        all_boxes_seen = []
        max_decel = 0.0
        max_iou_seen = 0.0
        rollover_seen = False
        latest_boxes = []

        for frame_idx, ts, boxes in frame_sequence:
            latest_boxes = boxes
            for b in boxes:
                all_boxes_seen.append(b)

            v_res = self.verifier.add_frame(frame_idx, ts, boxes)
            last_verification = v_res

            # Check kinematics over trajectories
            for t_id, traj in self.verifier.track_trajectories.items():
                if traj:
                    latest_p = traj[-1]
                    if latest_p.acceleration < 0:
                        decel_val = abs(latest_p.acceleration)
                        if decel_val > max_decel:
                            max_decel = decel_val

            # Check rollovers
            for b in boxes:
                hist = [p.bbox for p in self.verifier.track_trajectories.get(b.track_id or 0, [])[:-1]]
                is_roll, _, _ = self.physics.detect_rollover_or_tilt(b, hist)
                if is_roll:
                    rollover_seen = True

        if not frame_sequence:
            last_verification = VerificationResult(
                is_verified=False,
                confidence=0.0,
                verification_stage="NO_DATA",
                consecutive_frames_matched=0,
                total_window_frames=0,
                reasons=["No video frames provided"],
                suppressed_signals=[],
            )

        # Multi-Modal Fusion:
        # If frame sequence was under 3 frames (e.g. sensor-only alert or single snapshot), pass cv_confidence as None
        if last_verification and last_verification.total_window_frames >= 3:
            cv_conf = last_verification.confidence
        else:
            cv_conf = None

        fusion_result = self.fusion_engine.fuse(
            cv_confidence=cv_conf,
            sensor_telemetry=telemetry,
            prev_telemetry=prev_telemetry,
        )

        # 2. Determine Accident Type
        accident_type = self._determine_accident_type(latest_boxes, rollover_seen, telemetry)

        # 3. Severity Classification
        g_force = telemetry.accelerometer.magnitude_g if telemetry else None
        severity = self.severity_classifier.classify(
            boxes=latest_boxes if latest_boxes else all_boxes_seen[-4:],
            trajectories=self.verifier.track_trajectories,
            max_deceleration_ms2=max_decel,
            rollover_flag=rollover_seen,
            g_force_peak=g_force,
        )

        # 4. Explainability Report
        explainability = self.explainability_engine.generate_report(
            boxes=latest_boxes,
            verification=last_verification,
            severity=severity,
            fusion=fusion_result,
            accident_type=accident_type,
        )

        # Accident decision rule:
        # 1. Fused confidence >= threshold
        # 2. Not marked as FALSE_POSITIVE by temporal verifier
        # 3. Either verified temporally, corroborated by sensor, or strong sensor signal (>=0.70)
        is_accident = (
            (fusion_result.fused_confidence >= self.confidence_threshold)
            and (last_verification.verification_stage != "FALSE_POSITIVE" if last_verification else True)
            and (
                (last_verification and last_verification.verification_stage in ["VERIFIED", "MONITORING"])
                or fusion_result.is_corroborated
                or (telemetry is not None and fusion_result.sensor_confidence >= self.confidence_threshold)
            )
        )

        inference_time_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

        return DetectionInferenceResult(
            accident_detected=is_accident,
            confidence_score=fusion_result.fused_confidence,
            accident_type=accident_type if is_accident else "Normal Traffic",
            severity=severity,
            verification=last_verification,
            fusion=fusion_result,
            explainability=explainability,
            key_frame_boxes=latest_boxes,
            max_iou=round(max_iou_seen, 3),
            max_deceleration_ms2=round(max_decel, 2),
            inference_time_ms=inference_time_ms,
            recommendation=explainability.action_recommended,
        )

    def _determine_accident_type(
        self,
        boxes: List[BoundingBox],
        rollover: bool,
        telemetry: Optional[SensorTelemetryData],
    ) -> str:
        """Heuristic classification of accident type."""
        classes = [b.class_name.lower() for b in boxes]

        if telemetry and telemetry.airbag_deployed:
            return "High-G Vehicle Rollover / Airbag Trigger"

        if rollover:
            if any(c in ["motorcycle", "bike", "two_wheeler"] for c in classes):
                return "Motorcycle Skid & Rider Fall"
            return "Vehicle Overturning / Rollover"

        if any(c in ["pedestrian", "bicycle"] for c in classes) and len(boxes) >= 2:
            return "Pedestrian-Vehicle Collision"

        if any(c in ["auto", "auto_rickshaw"] for c in classes) and len(boxes) >= 2:
            return "Auto-Rickshaw Intersection Collision"

        if any(c in ["bus", "truck"] for c in classes) and len(boxes) >= 2:
            return "Commercial Heavy Vehicle Collision"

        if len(boxes) >= 3:
            return "Multi-Vehicle Highway Pileup"

        if len(boxes) == 2:
            return "Two-Vehicle Collision"

        return "Abnormal Roadside Kinetic Event"

    def evaluate_benchmark_scenario(self, scenario_id: str) -> Optional[DetectionInferenceResult]:
        """Runs inference on a predefined benchmark scenario."""
        scenarios = get_benchmark_scenarios()
        target = next((s for s in scenarios if s.scenario_id == scenario_id), None)
        if not target:
            return None

        frame_sequence = [(f.frame_idx, f.timestamp_s, f.boxes) for f in target.frames]
        telemetry = next((f.telemetry for f in target.frames if f.telemetry is not None), None)

        return self.process_frames(frame_sequence, telemetry=telemetry)
