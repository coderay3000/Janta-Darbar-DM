"""
Model Evaluation Module for Janta Darbar AI.
Calculates authentic scikit-learn metrics (Accuracy, Precision, Recall, F1, Confusion Matrix)
across all supported categories on held-out test data and evaluates Out-of-Scope detection.

ETHICAL SAFEGUARD:
No synthetic performance figures are fabricated.
Evaluation is strictly computed on held-out test splits without data leakage.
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

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, 
    precision_recall_fscore_support, 
    confusion_matrix, 
    classification_report
)

import config
from src.classifier import predict_grievance

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.evaluation")


def evaluate_classifier() -> Dict[str, Any]:
    """
    Runs authentic evaluation of the current classifier on:
    1. Held-out test dataset (data/processed/test.csv)
    2. Out-of-scope negative test dataset (data/processed/out_of_scope_test.csv)
    3. Language subsets (Hindi, English, Hinglish)
    """
    test_csv = config.DATA_PROCESSED_DIR / "test.csv"
    if not test_csv.exists():
        logger.warning("Processed test.csv not found. Running training to generate splits...")
        from training.train import train_model
        train_model()

    test_df = pd.read_csv(test_csv)
    logger.info(f"Evaluating classifier across {len(test_df)} in-domain test records...")

    y_true: List[str] = []
    y_pred: List[str] = []
    confidences: List[float] = []
    is_oos_flags: List[bool] = []
    lang_records: Dict[str, Dict[str, List]] = {"hindi": {"true": [], "pred": []}, "english": {"true": [], "pred": []}, "hinglish": {"true": [], "pred": []}}

    for _, row in test_df.iterrows():
        text = str(row["text"])
        true_cat = str(row["category"])
        lang = str(row.get("language", "unknown")).lower()

        pred_res = predict_grievance(text)
        pred_cat = pred_res["category"]

        y_true.append(true_cat)
        y_pred.append(pred_cat)
        confidences.append(pred_res["confidence"])
        is_oos_flags.append(pred_res.get("is_out_of_scope", False))

        if lang in lang_records:
            lang_records[lang]["true"].append(true_cat)
            lang_records[lang]["pred"].append(pred_cat)

    # 1. In-Domain Metrics
    accuracy = accuracy_score(y_true, y_pred)
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )

    unique_labels = sorted(list(set(y_true) | set(y_pred)))
    cm = confusion_matrix(y_true, y_pred, labels=unique_labels).tolist()
    detailed_report = classification_report(
        y_true, y_pred, labels=unique_labels, output_dict=True, zero_division=0
    )

    # 2. Language Breakdown Metrics
    language_performance = {}
    for lang, records in lang_records.items():
        if records["true"]:
            lang_acc = accuracy_score(records["true"], records["pred"])
            _, _, lang_f1, _ = precision_recall_fscore_support(
                records["true"], records["pred"], average="weighted", zero_division=0
            )
            language_performance[lang] = {
                "sample_count": len(records["true"]),
                "accuracy": round(float(lang_acc), 4),
                "weighted_f1": round(float(lang_f1), 4)
            }

    # 3. Out-of-Scope Negative Test Evaluation
    oos_csv = config.DATA_PROCESSED_DIR / "out_of_scope_test.csv"
    oos_metrics = {"total_samples": 0, "correctly_rejected": 0, "rejection_rate": 0.0}
    if oos_csv.exists():
        oos_df = pd.read_csv(oos_csv)
        oos_total = len(oos_df)
        oos_rejected = 0
        oos_confidences = []

        for _, row in oos_df.iterrows():
            pred_res = predict_grievance(str(row["text"]))
            oos_confidences.append(pred_res["confidence"])
            if pred_res["category"] == config.UNKNOWN_CATEGORY or pred_res.get("is_out_of_scope", False):
                oos_rejected += 1

        oos_metrics = {
            "total_samples": oos_total,
            "correctly_rejected": oos_rejected,
            "rejection_rate": round(float(oos_rejected / oos_total), 4) if oos_total else 0.0,
            "mean_out_of_scope_confidence": round(float(np.mean(oos_confidences)), 4) if oos_confidences else 0.0
        }

    results = {
        "dataset_size": len(test_df),
        "categories_evaluated": len(unique_labels),
        "accuracy": round(float(accuracy), 4),
        "weighted_precision": round(float(weighted_p), 4),
        "weighted_recall": round(float(weighted_r), 4),
        "weighted_f1": round(float(weighted_f1), 4),
        "macro_f1": round(float(macro_f1), 4),
        "mean_confidence": round(float(np.mean(confidences)), 4) if confidences else 0.0,
        "language_breakdown": language_performance,
        "out_of_scope_evaluation": oos_metrics,
        "confusion_matrix": {
            "labels": unique_labels,
            "matrix": cm
        },
        "detailed_classification_report": detailed_report
    }

    logger.info(
        f"Evaluation Complete - Accuracy: {results['accuracy'] * 100:.2f}%, "
        f"F1: {results['weighted_f1']:.4f}, OOS Rejection Rate: {oos_metrics['rejection_rate'] * 100:.2f}%"
    )
    return results


if __name__ == "__main__":
    report = evaluate_classifier()
    print("\n================ JANTA DARBAR AI EVALUATION REPORT ================")
    print(f"In-Domain Test Accuracy: {report['accuracy'] * 100:.2f}%")
    print(f"Weighted F1-Score:        {report['weighted_f1']:.4f}")
    print(f"Macro F1-Score:           {report['macro_f1']:.4f}")
    print(f"Mean Confidence Score:    {report['mean_confidence']:.4f}")
    print(f"\nLanguage Breakdown:")
    for lang, m in report["language_breakdown"].items():
        print(f"  - {lang.capitalize()}: Accuracy={m['accuracy']*100:.2f}%, F1={m['weighted_f1']:.4f} (N={m['sample_count']})")
    print(f"\nOut-of-Scope Detection:")
    print(f"  - Rejection Rate:        {report['out_of_scope_evaluation']['rejection_rate'] * 100:.2f}% (Rejected {report['out_of_scope_evaluation']['correctly_rejected']}/{report['out_of_scope_evaluation']['total_samples']})")
    print(f"  - Mean OOS Confidence:   {report['out_of_scope_evaluation'].get('mean_out_of_scope_confidence', 0.0):.4f}")
    print("\nDetailed Per-Category F1 Scores:")
    for cat in sorted(report["detailed_classification_report"].keys()):
        if cat not in ["accuracy", "macro avg", "weighted avg"]:
            c_data = report["detailed_classification_report"][cat]
            print(f"  - {cat:28s}: P={c_data['precision']:.2f}, R={c_data['recall']:.2f}, F1={c_data['f1-score']:.2f} (Support: {c_data['support']})")
