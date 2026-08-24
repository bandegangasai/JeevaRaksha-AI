"""
Temporal Verification Layer for Multi-Frame False-Positive Reduction.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from .physics_engine import BoundingBox, TrajectoryPoint, PhysicsEngine


@dataclass
class FrameObservation:
    frame_idx: int
    timestamp: float
    detected_boxes: List[BoundingBox]
    collision_pairs: List[Tuple[int, int]] = field(default_factory=list)  # (track_id_a, track_id_b)
    deceleration_anomalies: List[int] = field(default_factory=list)  # track_ids with severe deceleration
    rollover_anomalies: List[int] = field(default_factory=list)  # track_ids with rollover/fall
    max_iou: float = 0.0
    raw_anomaly_score: float = 0.0


@dataclass
class VerificationResult:
    is_verified: bool
    confidence: float
    verification_stage: str  # "UNCONFIRMED", "MONITORING", "VERIFIED", "FALSE_POSITIVE"
    consecutive_frames_matched: int
    total_window_frames: int
    reasons: List[str]
    suppressed_signals: List[str]


class TemporalVerifier:
    """
    Analyzes temporal patterns across a sliding window of video frames to suppress
    transient false alarms (e.g. sharp braking at traffic lights, camera shake, pedestrian crossings).
    """

    def __init__(
        self,
        window_size: int = 10,
        min_consecutive_frames: int = 4,
        confidence_threshold: float = 0.70,
        physics_engine: Optional[PhysicsEngine] = None,
    ):
        self.window_size = window_size
        self.min_consecutive_frames = min_consecutive_frames
        self.confidence_threshold = confidence_threshold
        self.physics = physics_engine or PhysicsEngine()
        self.frame_history: List[FrameObservation] = []
        self.track_trajectories: Dict[int, List[TrajectoryPoint]] = {}

    def reset(self):
        """Clears temporal state for a new video stream."""
        self.frame_history.clear()
        self.track_trajectories.clear()

    def add_frame(
        self,
        frame_idx: int,
        timestamp: float,
        boxes: List[BoundingBox],
    ) -> VerificationResult:
        """
        Ingests a new video frame observation, updates track trajectories,
        evaluates kinematics & geometry, and returns temporal verification result.
        """
        collision_pairs = []
        deceleration_anomalies = []
        rollover_anomalies = []
        max_iou = 0.0

        # Update trajectories and check kinematics
        for box in boxes:
            t_id = box.track_id if box.track_id is not None else 0
            if t_id not in self.track_trajectories:
                self.track_trajectories[t_id] = []

            traj = self.track_trajectories[t_id]
            if not traj:
                point = TrajectoryPoint(frame_idx, timestamp, box, (0.0, 0.0), 0.0, 0.0)
            else:
                point = self.physics.calculate_kinematics(traj[-1], box, frame_idx, timestamp)

            traj.append(point)
            # Keep trajectory history bounded
            if len(traj) > 30:
                traj.pop(0)

            # Check severe deceleration anomaly
            if point.acceleration < -self.physics.deceleration_threshold_ms2:
                deceleration_anomalies.append(t_id)

            # Check rollover / tilt anomaly
            historical_boxes = [p.bbox for p in traj[:-1]]
            is_rollover, angle, _ = self.physics.detect_rollover_or_tilt(box, historical_boxes)
            if is_rollover:
                rollover_anomalies.append(t_id)

        # Check pairwise bounding box overlap & IoU
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                box_a = boxes[i]
                box_b = boxes[j]
                iou = self.physics.compute_iou(box_a, box_b)
                if iou > max_iou:
                    max_iou = iou

                if self.physics.check_overlap(box_a, box_b):
                    id_a = box_a.track_id or i
                    id_b = box_b.track_id or j
                    collision_pairs.append((id_a, id_b))

        # Raw anomaly heuristic for single frame
        raw_score = 0.0
        if collision_pairs:
            raw_score += 0.45 * min(1.0, max_iou / 0.3)
        if deceleration_anomalies:
            raw_score += 0.30
        if rollover_anomalies:
            raw_score += 0.40
        raw_score = min(1.0, raw_score)

        obs = FrameObservation(
            frame_idx=frame_idx,
            timestamp=timestamp,
            detected_boxes=boxes,
            collision_pairs=collision_pairs,
            deceleration_anomalies=deceleration_anomalies,
            rollover_anomalies=rollover_anomalies,
            max_iou=max_iou,
            raw_anomaly_score=raw_score,
        )

        self.frame_history.append(obs)
        if len(self.frame_history) > self.window_size:
            self.frame_history.pop(0)

        return self._evaluate_window()

    def _evaluate_window(self) -> VerificationResult:
        """Evaluates multi-frame temporal criteria over the sliding window."""
        n_frames = len(self.frame_history)
        if n_frames < 3:
            return VerificationResult(
                is_verified=False,
                confidence=0.0,
                verification_stage="MONITORING",
                consecutive_frames_matched=0,
                total_window_frames=n_frames,
                reasons=["Collecting initial baseline frames"],
                suppressed_signals=[],
            )

        # Count frames with strong anomaly evidence
        anomalous_frames = 0
        consecutive_streak = 0
        max_streak = 0
        has_collision_contact = False
        has_persistent_tilt = False
        has_sustained_decel = False

        reasons = []
        suppressed = []

        for obs in self.frame_history:
            is_anomaly = (
                obs.raw_anomaly_score > 0.40
                or len(obs.collision_pairs) > 0
                or len(obs.rollover_anomalies) > 0
            )

            if is_anomaly:
                anomalous_frames += 1
                consecutive_streak += 1
                max_streak = max(max_streak, consecutive_streak)
            else:
                consecutive_streak = 0

            if obs.collision_pairs:
                has_collision_contact = True
            if obs.rollover_anomalies:
                has_persistent_tilt = True
            if obs.deceleration_anomalies:
                has_sustained_decel = True

        anomaly_ratio = anomalous_frames / float(n_frames)

        # Base temporal confidence calculation
        temporal_confidence = (0.5 * anomaly_ratio) + (0.5 * min(1.0, max_streak / self.min_consecutive_frames))

        # Check for false-positive conditions:
        # Case A: Harsh braking without any collision overlap or vehicle tilt (e.g. stopping at amber light)
        if has_sustained_decel and not has_collision_contact and not has_persistent_tilt:
            suppressed.append("Harsh braking detected without contact geometry - suppressed false alarm")
            temporal_confidence *= 0.35

        # Case B: Brief transient 1-frame occlusion/flicker
        if max_streak < 2 and n_frames >= 5:
            suppressed.append("Transient 1-frame anomaly spike suppressed (does not persist)")
            temporal_confidence *= 0.20

        # Build human-readable reasons
        if has_collision_contact:
            reasons.append(f"Spatial vehicle bounding box intersection sustained over {max_streak} frames")
        if has_persistent_tilt:
            reasons.append("Vehicle rollover / motorcycle fall geometry confirmed across frames")
        if has_sustained_decel:
            reasons.append("Sudden kinetic deceleration profile observed")

        is_verified = (max_streak >= self.min_consecutive_frames) and (temporal_confidence >= self.confidence_threshold)

        if is_verified:
            stage = "VERIFIED"
        elif temporal_confidence > 0.40:
            stage = "MONITORING"
        elif suppressed:
            stage = "FALSE_POSITIVE"
        else:
            stage = "UNCONFIRMED"

        return VerificationResult(
            is_verified=is_verified,
            confidence=round(min(0.99, max(0.0, temporal_confidence)), 3),
            verification_stage=stage,
            consecutive_frames_matched=max_streak,
            total_window_frames=n_frames,
            reasons=reasons,
            suppressed_signals=suppressed,
        )
