"""
Physics Engine for Kinematic Analysis, Collision Geometry & Trajectory Anomaly Detection.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import math


@dataclass
class BoundingBox:
    x: float  # Top-left x
    y: float  # Top-left y
    w: float  # Width
    h: float  # Height
    class_name: str = "vehicle"
    confidence: float = 0.90
    track_id: Optional[int] = None

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def centroid(self) -> Tuple[float, float]:
        return (self.x + self.w / 2.0, self.y + self.h / 2.0)

    @property
    def aspect_ratio(self) -> float:
        # width / height
        return self.w / max(self.h, 1e-4)

    @property
    def area(self) -> float:
        return self.w * self.h


@dataclass
class TrajectoryPoint:
    frame_idx: int
    timestamp: float
    bbox: BoundingBox
    velocity: Tuple[float, float] = (0.0, 0.0)  # (vx, vy) in px/s or m/s
    speed: float = 0.0  # scalar speed magnitude
    acceleration: float = 0.0  # scalar acceleration (negative = deceleration)


class PhysicsEngine:
    """
    Computes kinematics, bounding box intersections, rapid deceleration gradients,
    aspect ratio inversions (rollover / motorcycle fall), and trajectory convergence.
    """

    def __init__(
        self,
        pixel_to_meter_ratio: float = 0.05,
        fps: float = 30.0,
        deceleration_threshold_ms2: float = 8.0,  # ~0.8g deceleration is emergency braking
        severe_deceleration_ms2: float = 18.0,   # >1.8g indicates sudden barrier/vehicle impact
        iou_collision_threshold: float = 0.15,
    ):
        self.pixel_to_meter_ratio = pixel_to_meter_ratio
        self.fps = fps
        self.dt = 1.0 / max(fps, 1.0)
        self.deceleration_threshold_ms2 = deceleration_threshold_ms2
        self.severe_deceleration_ms2 = severe_deceleration_ms2
        self.iou_collision_threshold = iou_collision_threshold

    def compute_iou(self, box_a: BoundingBox, box_b: BoundingBox) -> float:
        """Computes Intersection over Union between two bounding boxes."""
        xA = max(box_a.x, box_b.x)
        yA = max(box_a.y, box_b.y)
        xB = min(box_a.x2, box_b.x2)
        yB = min(box_a.y2, box_b.y2)

        inter_width = max(0.0, xB - xA)
        inter_height = max(0.0, yB - yA)
        inter_area = inter_width * inter_height

        if inter_area <= 0.0:
            return 0.0

        box_a_area = box_a.area
        box_b_area = box_b.area
        union_area = box_a_area + box_b_area - inter_area

        if union_area <= 0.0:
            return 0.0

        return inter_area / union_area

    def check_overlap(self, box_a: BoundingBox, box_b: BoundingBox) -> bool:
        """Returns True if two bounding boxes physically overlap beyond threshold."""
        return self.compute_iou(box_a, box_b) >= self.iou_collision_threshold

    def calculate_kinematics(
        self,
        prev_point: TrajectoryPoint,
        current_bbox: BoundingBox,
        current_frame: int,
        current_time: float,
    ) -> TrajectoryPoint:
        """Calculates instantaneous velocity, speed, and acceleration from previous frame."""
        dt = max(current_time - prev_point.timestamp, 1e-4)

        c1 = prev_point.bbox.centroid
        c2 = current_bbox.centroid

        # Displacement in pixels converted to meters
        dx_m = (c2[0] - c1[0]) * self.pixel_to_meter_ratio
        dy_m = (c2[1] - c1[1]) * self.pixel_to_meter_ratio

        vx = dx_m / dt
        vy = dy_m / dt
        speed = math.hypot(vx, vy)

        # Acceleration: (speed_t - speed_{t-1}) / dt
        accel = (speed - prev_point.speed) / dt

        return TrajectoryPoint(
            frame_idx=current_frame,
            timestamp=current_time,
            bbox=current_bbox,
            velocity=(vx, vy),
            speed=speed,
            acceleration=accel,
        )

    def detect_rollover_or_tilt(
        self,
        current_bbox: BoundingBox,
        historical_bboxes: List[BoundingBox],
    ) -> Tuple[bool, float, str]:
        """
        Detects vehicle rollover or motorcycle fall.
        Normal motorcycle: vertical aspect ratio (w/h ~ 0.35-0.60).
        Fallen/skidded motorcycle: aspect ratio flips to > 1.25.
        Normal car/truck: aspect ratio w/h ~ 1.2 - 2.2.
        Rolled/overturned car: aspect ratio flips significantly or height expands abnormally.
        """
        curr_ar = current_bbox.aspect_ratio

        if current_bbox.class_name.lower() in ["motorcycle", "bike", "two_wheeler"]:
            if curr_ar > 1.2:
                # Fallen motorcycle
                tilt_angle = min(90.0, (curr_ar - 0.5) * 60.0)
                return True, tilt_angle, "Motorcycle fallen / horizontal tilt detected"

        if current_bbox.class_name.lower() in ["car", "auto", "auto_rickshaw", "bus", "truck"]:
            if historical_bboxes and len(historical_bboxes) >= 3:
                baseline_ar = sum(b.aspect_ratio for b in historical_bboxes[:3]) / min(3, len(historical_bboxes))
                # Sudden aspect ratio change > 50% indicates rollover
                ratio_shift = abs(curr_ar - baseline_ar) / max(baseline_ar, 1e-4)
                if ratio_shift > 0.55:
                    tilt_angle = min(90.0, ratio_shift * 75.0)
                    return True, tilt_angle, f"Vehicle rollover / abnormal inversion detected (shift {ratio_shift:.1%})"

        return False, 0.0, "Normal orientation"

    def calculate_trajectory_convergence(
        self,
        traj_a: List[TrajectoryPoint],
        traj_b: List[TrajectoryPoint],
    ) -> Tuple[bool, float, float]:
        """
        Calculates whether two vehicle trajectories are converging on a collision path.
        Returns: (is_converging, convergence_angle_deg, minimum_distance_meters)
        """
        if not traj_a or not traj_b:
            return False, 0.0, 999.0

        pA = traj_a[-1]
        pB = traj_b[-1]

        cA = pA.bbox.centroid
        cB = pB.bbox.centroid

        dist_px = math.hypot(cB[0] - cA[0], cB[1] - cA[1])
        dist_m = dist_px * self.pixel_to_meter_ratio

        vA = pA.velocity
        vB = pB.velocity

        speedA = pA.speed
        speedB = pB.speed

        if speedA < 0.5 and speedB < 0.5:
            # Both stationary
            return False, 0.0, dist_m

        # Dot product for vector angle
        dot = (vA[0] * vB[0]) + (vA[1] * vB[1])
        denom = max(speedA * speedB, 1e-4)
        cos_theta = max(-1.0, min(1.0, dot / denom))
        angle_deg = math.degrees(math.acos(cos_theta))

        # Converging if moving towards each other (angle near 180 deg for head-on, ~90 for T-bone) and close distance
        is_converging = (dist_m < 8.0) and (angle_deg > 45.0)

        return is_converging, angle_deg, dist_m
