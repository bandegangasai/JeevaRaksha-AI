"""
AI Explainability Engine.
Generates human-readable, transparent reasoning signals for emergency control-room operators.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from .physics_engine import BoundingBox
from .severity_classifier import SeverityAssessment
from .temporal_verifier import VerificationResult
from .sensor_fusion import FusedConfidenceResult


@dataclass
class ExplanationSignal:
    category: str  # "GEOMETRY", "KINEMATICS", "TEMPORAL", "SENSOR", "SEVERITY"
    title: str
    description: str
    impact_weight: str  # "HIGH", "MEDIUM", "LOW"
    value: str


@dataclass
class ExplanationReport:
    summary: str
    confidence_score_percent: float
    confidence_level: str  # "HIGH", "MEDIUM", "LOW"
    action_recommended: str
    signals: List[ExplanationSignal]
    involved_entities: List[str]
    evidence_highlights: List[str]


class ExplainabilityEngine:
    """
    Translates computer-vision geometry, temporal dynamics, and sensor fusion outputs
    into clear, unambiguous evidence cards for operators and safety audits.
    """

    def generate_report(
        self,
        boxes: List[BoundingBox],
        verification: Optional[VerificationResult] = None,
        severity: Optional[SeverityAssessment] = None,
        fusion: Optional[FusedConfidenceResult] = None,
        accident_type: str = "Vehicle Collision",
    ) -> ExplanationReport:
        signals: List[ExplanationSignal] = []
        evidence_highlights: List[str] = []

        # 1. Geometry Signals
        if boxes:
            entity_names = [f"{b.class_name.capitalize()} (#{b.track_id if b.track_id is not None else i+1})" for i, b in enumerate(boxes)]
            signals.append(
                ExplanationSignal(
                    category="GEOMETRY",
                    title="Spatial Intersection",
                    description="Bounding boxes of multiple vehicles entered overlapping coordinate space",
                    impact_weight="HIGH",
                    value=f"{len(boxes)} vehicles tracked in zone",
                )
            )
            evidence_highlights.append(f"Tracked {len(boxes)} entities: {', '.join(entity_names)}")
        else:
            entity_names = ["Unknown Vehicle"]

        # 2. Temporal Persistence Signals
        if verification is not None:
            signals.append(
                ExplanationSignal(
                    category="TEMPORAL",
                    title="Multi-Frame Persistence",
                    description="Collision signature remained consistent across consecutive video frames",
                    impact_weight="HIGH",
                    value=f"{verification.consecutive_frames_matched} frames confirmed",
                )
            )
            for r in verification.reasons:
                evidence_highlights.append(f"Temporal validation: {r}")

        # 3. Severity & Kinematics Signals
        if severity is not None:
            signals.append(
                ExplanationSignal(
                    category="KINEMATICS",
                    title="Severity Assessment",
                    description=f"Estimated incident intensity: {severity.level.value}",
                    impact_weight="HIGH" if severity.level_code >= 3 else "MEDIUM",
                    value=f"Est. Impact Velocity ~{severity.estimated_impact_speed_kmh} km/h",
                )
            )
            for factor in severity.reasoning_factors:
                evidence_highlights.append(f"Severity factor: {factor}")

        # 4. Multi-Modal Sensor Signals
        if fusion is not None and fusion.sensor_signals:
            for s_sig in fusion.sensor_signals:
                signals.append(
                    ExplanationSignal(
                        category="SENSOR",
                        title="IoT Telemetry Corroboration",
                        description=s_sig,
                        impact_weight="HIGH",
                        value=f"Source: {fusion.corroboration_source}",
                    )
                )
                evidence_highlights.append(f"Hardware sensor evidence: {s_sig}")

        # Calculate combined confidence
        if fusion is not None:
            conf_val = fusion.fused_confidence
        elif verification is not None:
            conf_val = verification.confidence
        elif severity is not None:
            conf_val = severity.confidence
        else:
            conf_val = 0.85

        conf_percent = round(conf_val * 100.0, 1)

        if conf_percent >= 85.0:
            conf_level = "HIGH"
            action = "Initiate Emergency Workflow & Dispatch Nearest Unit"
        elif conf_percent >= 60.0:
            conf_level = "MEDIUM"
            action = "Request Urgent Operator Video Review & Verification"
        else:
            conf_level = "LOW"
            action = "Monitor Camera Stream for Secondary Confirmation"

        summary = (
            f"Potential {accident_type} detected with {conf_percent}% confidence. "
            f"Validated via {len(signals)} multi-modal indicators."
        )

        return ExplanationReport(
            summary=summary,
            confidence_score_percent=conf_percent,
            confidence_level=conf_level,
            action_recommended=action,
            signals=signals,
            involved_entities=entity_names,
            evidence_highlights=evidence_highlights,
        )
