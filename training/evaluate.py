"""
Model Evaluation Module for Janta Darbar AI.
Calculates authentic metrics (Accuracy, Precision, Recall, F1, Confusion Matrix)
using scikit-learn on the test dataset.
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report

import config
from src.classifier import predict_grievance

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.evaluation")


def evaluate_classifier_on_dataset(dataset_path: str = None) -> Dict[str, Any]:
    """
    Runs actual evaluation of the current classifier on the synthetic test dataset.
    Returns honest scikit-learn metrics without fabrication.
    """
    if dataset_path is None:
        dataset_path = config.DATA_RAW_DIR / "synthetic_grievances.json"

    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    y_true: List[str] = []
    y_pred: List[str] = []
    confidences: List[float] = []

    logger.info(f"Evaluating classifier across {len(data)} test records...")

    for item in data:
        text = item["text"]
        true_cat = item["category"]
        pred_res = predict_grievance(text)

        y_true.append(true_cat)
        y_pred.append(pred_res["category"])
        confidences.append(pred_res["confidence"])

    # Calculate scikit-learn metrics
    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=0)
    
    unique_labels = sorted(list(set(y_true)))
    cm = confusion_matrix(y_true, y_pred, labels=unique_labels).tolist()
    report = classification_report(y_true, y_pred, labels=unique_labels, output_dict=True, zero_division=0)

    results = {
        "dataset_size": len(data),
        "categories": unique_labels,
        "accuracy": round(float(accuracy), 4),
        "weighted_precision": round(float(precision), 4),
        "weighted_recall": round(float(recall), 4),
        "weighted_f1": round(float(f1), 4),
        "mean_confidence": round(float(sum(confidences) / len(confidences)), 4) if confidences else 0.0,
        "confusion_matrix": {
            "labels": unique_labels,
            "matrix": cm
        },
        "detailed_classification_report": report
    }

    logger.info(f"Evaluation Complete - Accuracy: {results['accuracy'] * 100:.2f}%, F1: {results['weighted_f1']:.4f}")
    return results


if __name__ == "__main__":
    metrics = evaluate_classifier_on_dataset()
    print("\n================ JANTA DARBAR AI EVALUATION REPORT ================")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
