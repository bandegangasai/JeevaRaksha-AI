"""
Multi-Modal Sensor Fusion Engine for Combining Computer Vision and IoT Telemetry.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, List
import math


@dataclass
class AccelerometerData:
    x: float  # m/s^2 or g
    y: float
    z: float

    @property
    def magnitude_g(self) -> float:
        """Returns total acceleration magnitude in g (assuming input in m/s^2)."""
        # If already normalized in g (e.g. total ~1.0 at rest):
        mag = math.sqrt(self.x**2 + self.y**2 + self.z**2)
        if mag > 30.0:  # clearly in m/s^2
            return mag / 9.80665
        return mag


@dataclass
class GyroscopeData:
    pitch_rate: float  # deg/s
    roll_rate: float   # deg/s
    yaw_rate: float    # deg/s

    @property
    def max_angular_rate(self) -> float:
        return max(abs(self.pitch_rate), abs(self.roll_rate), abs(self.yaw_rate))


@dataclass
class GPSData:
    latitude: float
    longitude: float
    speed_kmh: float
    heading: float = 0.0
    altitude: float = 0.0
    accuracy_m: float = 3.0


@dataclass
class SensorTelemetryData:
    device_id: str
    timestamp: float
    accelerometer: AccelerometerData
    gyroscope: GyroscopeData
    gps: GPSData
    airbag_deployed: bool = False
    impact_sensor_flag: bool = False
    battery_level: float = 100.0


@dataclass
class FusedConfidenceResult:
    fused_confidence: float
    cv_confidence: float
    sensor_confidence: float
    is_corroborated: bool
    corroboration_source: str  # "CV_ONLY", "SENSOR_ONLY", "CV_AND_SENSOR_FUSED"
    sensor_signals: List[str]
    fusion_weights: Dict[str, float]


class SensorFusionEngine:
    """
    Combines Vision-based inference with IoT accelerometer/gyroscope/GPS telemetry.
    Computes unified incident confidence and cross-modal corroboration.
    """

    def __init__(
        self,
        weight_cv: float = 0.60,
        weight_sensor: float = 0.40,
        g_force_minor_threshold: float = 2.5,   # 2.5g
        g_force_severe_threshold: float = 5.0,  # 5.0g
        roll_rate_threshold: float = 120.0,     # 120 deg/s
    ):
        self.w_cv = weight_cv
        self.w_sensor = weight_sensor
        self.g_minor = g_force_minor_threshold
        self.g_severe = g_force_severe_threshold
        self.roll_threshold = roll_rate_threshold

    def evaluate_sensor_telemetry(
        self,
        telemetry: SensorTelemetryData,
        prev_telemetry: Optional[SensorTelemetryData] = None,
    ) -> Tuple[float, List[str]]:
        """
        Evaluates raw IoT sensor data and computes a sensor crash confidence score [0.0 - 1.0].
        """
        signals = []
        score = 0.0

        g_mag = telemetry.accelerometer.magnitude_g
        max_rot = telemetry.gyroscope.max_angular_rate

        # 1. High-G Impact Evaluation
        if g_mag >= self.g_severe:
            score += 0.55
            signals.append(f"Severe Impact G-Force: {g_mag:.2f}g (threshold: >{self.g_severe}g)")
        elif g_mag >= self.g_minor:
            score += 0.30
            signals.append(f"Moderate Impact G-Force: {g_mag:.2f}g")

        # 2. Extreme Angular Rotation / Rollover Check
        if max_rot >= self.roll_threshold:
            score += 0.35
            signals.append(f"Abnormal Angular Velocity: {max_rot:.1f}°/s (Rollover signature)")

        # 3. Hardware Airbag or Impact Switch Flag
        if telemetry.airbag_deployed:
            score += 0.60
            signals.append("Hardware Airbag Deployment Signal received")

        if telemetry.impact_sensor_flag:
            score += 0.30
            signals.append("Vehicle Impact Switch triggered")

        # 4. GPS Sudden Speed Drop Check
        if prev_telemetry is not None:
            dt = max(telemetry.timestamp - prev_telemetry.timestamp, 1e-3)
            speed_drop = prev_telemetry.gps.speed_kmh - telemetry.gps.speed_kmh
            if speed_drop > 25.0 and dt < 1.5:
                score += 0.25
                signals.append(f"Sudden GPS Velocity Drop: -{speed_drop:.1f} km/h in {dt:.1f}s")

        normalized_score = min(0.99, max(0.0, score))
        return normalized_score, signals

    def fuse(
        self,
        cv_confidence: Optional[float] = None,
        sensor_telemetry: Optional[SensorTelemetryData] = None,
        prev_telemetry: Optional[SensorTelemetryData] = None,
    ) -> FusedConfidenceResult:
        """
        Fuses Computer Vision and Sensor Telemetry.
        Handles CV-only, Sensor-only, and fully fused scenarios.
        """
        sensor_conf = 0.0
        sensor_signals = []

        if sensor_telemetry is not None:
            sensor_conf, sensor_signals = self.evaluate_sensor_telemetry(sensor_telemetry, prev_telemetry)

        if cv_confidence is not None and sensor_telemetry is not None:
            # Multi-Modal Fusion: Both signals present
            # Boost confidence when both independent modalities agree
            base_fused = (self.w_cv * cv_confidence) + (self.w_sensor * sensor_conf)
            if cv_confidence > 0.60 and sensor_conf > 0.50:
                # Synergy bonus for multi-modal agreement
                fused = min(0.99, base_fused * 1.20)
            else:
                fused = base_fused

            source = "CV_AND_SENSOR_FUSED"
            is_corroborated = True
            weights = {"computer_vision": self.w_cv, "iot_sensor": self.w_sensor}

        elif cv_confidence is not None:
            # CV Only
            fused = cv_confidence
            source = "CV_ONLY"
            is_corroborated = False
            weights = {"computer_vision": 1.0, "iot_sensor": 0.0}

        elif sensor_telemetry is not None:
            # Sensor Only
            fused = sensor_conf
            source = "SENSOR_ONLY"
            is_corroborated = False
            weights = {"computer_vision": 0.0, "iot_sensor": 1.0}

        else:
            fused = 0.0
            source = "NONE"
            is_corroborated = False
            weights = {}

        return FusedConfidenceResult(
            fused_confidence=round(min(0.99, max(0.0, fused)), 3),
            cv_confidence=round(cv_confidence if cv_confidence is not None else 0.0, 3),
            sensor_confidence=round(sensor_conf, 3),
            is_corroborated=is_corroborated,
            corroboration_source=source,
            sensor_signals=sensor_signals,
            fusion_weights=weights,
        )
