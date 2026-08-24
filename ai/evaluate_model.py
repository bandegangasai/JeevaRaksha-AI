"""
Automated Model Evaluation & Benchmark Benchmark Suite for JeevaRaksha AI.
Calculates Precision, Recall, F1-Score, Confusion Matrix, and Latency Metrics.
"""

import time
import json
from typing import Dict, Any, List
from .detector import AccidentDetector
from .demo_scenarios import get_benchmark_scenarios


def run_evaluation() -> Dict[str, Any]:
    """Runs standard evaluation across all benchmark scenarios."""
    detector = AccidentDetector(confidence_threshold=0.65)
    scenarios = get_benchmark_scenarios()

    tp = 0  # True Positive: Crash correctly detected
    fp = 0  # False Positive: Normal traffic falsely alerted as crash
    tn = 0  # True Negative: Normal traffic correctly ignored
    fn = 0  # False Negative: Crash missed

    latencies_ms = []
    results_detail = []

    for sc in scenarios:
        t0 = time.perf_counter()
        res = detector.evaluate_benchmark_scenario(sc.scenario_id)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        latencies_ms.append(elapsed_ms)

        detected = res.accident_detected if res else False
        expected = sc.expected_accident

        if expected and detected:
            tp += 1
            classification = "TP"
        elif not expected and not detected:
            tn += 1
            classification = "TN"
        elif not expected and detected:
            fp += 1
            classification = "FP"
        else:
            fn += 1
            classification = "FN"

        results_detail.append({
            "scenario_id": sc.scenario_id,
            "title": sc.title,
            "category": sc.category,
            "expected_accident": expected,
            "detected_accident": detected,
            "confidence": res.confidence_score if res else 0.0,
            "severity_level": res.severity.level.value if (res and detected) else "None",
            "verification_stage": res.verification.verification_stage if res else "N/A",
            "classification": classification,
            "latency_ms": round(elapsed_ms, 2),
        })

    total = len(scenarios)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1_score = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / total if total > 0 else 1.0
    avg_latency = sum(latencies_ms) / len(latencies_ms) if latencies_ms else 0.0

    eval_report = {
        "benchmark_date": "2026-08-24",
        "total_scenarios_evaluated": total,
        "metrics": {
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1_score, 4),
            "false_positive_rate": round(fp / (fp + tn) if (fp + tn) > 0 else 0.0, 4),
            "false_negative_rate": round(fn / (fn + tp) if (fn + tp) > 0 else 0.0, 4),
            "average_latency_ms": round(avg_latency, 2),
            "throughput_fps": round(1000.0 / max(avg_latency, 1e-3), 1),
        },
        "confusion_matrix": {
            "true_positives": tp,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
        },
        "scenario_results": results_detail,
    }

    return eval_report


if __name__ == "__main__":
    report = run_evaluation()
    print("=" * 60)
    print("JEEVARAKSHA AI — MODEL EVALUATION REPORT")
    print("=" * 60)
    print(f"Accuracy:  {report['metrics']['accuracy'] * 100:.1f}%")
    print(f"Precision: {report['metrics']['precision'] * 100:.1f}%")
    print(f"Recall:    {report['metrics']['recall'] * 100:.1f}%")
    print(f"F1-Score:  {report['metrics']['f1_score'] * 100:.1f}%")
    print(f"Avg Latency: {report['metrics']['average_latency_ms']} ms ({report['metrics']['throughput_fps']} FPS)")
    print(f"Confusion Matrix: TP={report['confusion_matrix']['true_positives']}, TN={report['confusion_matrix']['true_negatives']}, FP={report['confusion_matrix']['false_positives']}, FN={report['confusion_matrix']['false_negatives']}")
    print("=" * 60)
