"""
JeevaRaksha AI - AI Computer Vision, Physics & Sensor Fusion Module
"""

from .physics_engine import PhysicsEngine, TrajectoryPoint, BoundingBox
from .temporal_verifier import TemporalVerifier, FrameObservation
from .sensor_fusion import SensorFusionEngine, SensorTelemetryData
from .severity_classifier import SeverityClassifier, SeverityLevel, SeverityAssessment
from .explainability import ExplainabilityEngine, ExplanationReport
from .detector import AccidentDetector
from .demo_scenarios import BenchmarkScenario, get_benchmark_scenarios

__all__ = [
    "PhysicsEngine",
    "TrajectoryPoint",
    "BoundingBox",
    "TemporalVerifier",
    "FrameObservation",
    "SensorFusionEngine",
    "SensorTelemetryData",
    "SeverityClassifier",
    "SeverityLevel",
    "SeverityAssessment",
    "ExplainabilityEngine",
    "ExplanationReport",
    "AccidentDetector",
    "BenchmarkScenario",
    "get_benchmark_scenarios",
]
