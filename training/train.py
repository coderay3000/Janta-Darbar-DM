"""
Training Pipeline for Janta Darbar AI Grievance Classifier.
Implements a lightweight, trainable TF-IDF + Calibrated Linear SVM / Logistic Regression
baseline supporting Hindi, English, and Hinglish on CPU.

Performs:
1. Stratified Train / Validation / Test data splitting (preventing data leakage)
2. Character + Word n-gram feature union
3. Model training with CalibratedClassifierCV (Platt scaling probability calibration)
4. Threshold validation against held-out validation set and out-of-scope data
5. Model artifact serialization (joblib)
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, Tuple
import joblib

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, classification_report

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.training")


def load_dataset(data_path: Path = config.DATA_RAW_DIR / "synthetic_grievances.json") -> pd.DataFrame:
    """Load raw dataset from JSON or CSV."""
    logger.info(f"Loading grievance dataset from {data_path}...")
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at {data_path}")

    if data_path.suffix == ".json":
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        df = pd.DataFrame(data)
    elif data_path.suffix == ".csv":
        df = pd.read_csv(data_path)
    else:
        raise ValueError(f"Unsupported file format: {data_path.suffix}")

    logger.info(f"Loaded {len(df)} records across {df['category'].nunique()} categories.")
    return df


def prepare_data_splits(
    df: pd.DataFrame, 
    test_size: float = 0.15, 
    val_size: float = 0.15, 
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split dataset into stratified Train, Validation, and Test sets."""
    # First split train+val and test
    train_val_df, test_df = train_test_split(
        df, 
        test_size=test_size, 
        stratify=df["category"], 
        random_state=random_state
    )

    # Split train and val
    val_ratio_adjusted = val_size / (1.0 - test_size)
    train_df, val_df = train_test_split(
        train_val_df, 
        test_size=val_ratio_adjusted, 
        stratify=train_val_df["category"], 
        random_state=random_state
    )

    logger.info(f"Splits prepared - Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    return train_df, val_df, test_df


def save_processed_splits(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
    """Save processed splits and out-of-scope test set to data/processed."""
    config.DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(config.DATA_PROCESSED_DIR / "train.csv", index=False)
    val_df.to_csv(config.DATA_PROCESSED_DIR / "val.csv", index=False)
    test_df.to_csv(config.DATA_PROCESSED_DIR / "test.csv", index=False)
    
    # Also save out-of-scope test set if available
    oos_raw = config.DATA_RAW_DIR / "out_of_scope_samples.json"
    if oos_raw.exists():
        with open(oos_raw, "r", encoding="utf-8") as f:
            oos_data = json.load(f)
        pd.DataFrame(oos_data).to_csv(config.DATA_PROCESSED_DIR / "out_of_scope_test.csv", index=False)
        logger.info(f"Saved out_of_scope_test.csv ({len(oos_data)} samples)")

    logger.info(f"Saved processed dataset splits to {config.DATA_PROCESSED_DIR}")


def build_pipeline() -> Pipeline:
    """
    Constructs a CPU-optimized multilingual TF-IDF + Calibrated Linear SVM pipeline.
    Combines word n-grams (1-2) with character n-grams (3-5) within word boundaries.
    Uses CalibratedClassifierCV to provide authentic, calibrated probabilities.
    """
    features = FeatureUnion([
        ("word_tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            analyzer="word",
            token_pattern=r'(?u)\b\w+\b',
            min_df=1,
            sublinear_tf=True
        )),
        ("char_tfidf", TfidfVectorizer(
            ngram_range=(3, 5),
            analyzer="char_wb",
            min_df=1,
            sublinear_tf=True
        ))
    ])

    base_svm = LinearSVC(
        C=1.5,
        class_weight="balanced",
        random_state=42
    )

    # 3-fold cross validation Platt scaling for true calibrated probabilities
    calibrated_clf = CalibratedClassifierCV(
        estimator=base_svm,
        cv=3,
        method="sigmoid"
    )

    return Pipeline([
        ("features", features),
        ("clf", calibrated_clf)
    ])


def validate_threshold(
    pipeline: Pipeline, 
    val_df: pd.DataFrame, 
    oos_path: Path
) -> float:
    """
    Validate confidence threshold on held-out validation set and out-of-scope data.
    Finds a balanced threshold that preserves in-domain accuracy while rejecting out-of-scope noise.
    """
    val_texts = val_df["text"].tolist()
    val_labels = val_df["category"].tolist()
    
    val_probs = pipeline.predict_proba(val_texts)
    val_max_probs = np.max(val_probs, axis=1)
    classes = pipeline.classes_
    val_preds = classes[np.argmax(val_probs, axis=1)]

    oos_max_probs = []
    if oos_path.exists():
        with open(oos_path, "r", encoding="utf-8") as f:
            oos_records = json.load(f)
        oos_texts = [r["text"] for r in oos_records]
        if oos_texts:
            oos_probs = pipeline.predict_proba(oos_texts)
            oos_max_probs = np.max(oos_probs, axis=1)

    # Search for balanced threshold between 0.22 and 0.34
    best_threshold = 0.28
    best_score = -1.0

    for thresh in np.arange(0.22, 0.34, 0.02):
        thresh = round(thresh, 2)
        # In-domain retained correct predictions
        in_domain_retained = sum(
            1 for pred, true, prob in zip(val_preds, val_labels, val_max_probs)
            if prob >= thresh and pred == true
        )
        in_domain_acc = in_domain_retained / len(val_labels) if len(val_labels) else 0

        # Out-of-scope rejection rate (correctly identifying as Unknown / Out of Scope)
        oos_rejected = sum(1 for p in oos_max_probs if p < thresh) if len(oos_max_probs) else 0
        oos_reject_rate = oos_rejected / len(oos_max_probs) if len(oos_max_probs) else 1.0

        # Objective: balanced operating point
        combined_score = 0.60 * in_domain_acc + 0.40 * oos_reject_rate
        if combined_score > best_score:
            best_score = combined_score
            best_threshold = thresh

    logger.info(f"Validated optimal threshold: {best_threshold:.2f} (Combined val score: {best_score:.4f})")
    return float(best_threshold)


def train_model() -> Dict[str, Any]:
    """Execute complete training pipeline and serialize artifact."""
    logger.info("Starting Janta Darbar AI Classifier Training...")
    
    # 1. Load data
    df = load_dataset()
    
    # 2. Split data
    train_df, val_df, test_df = prepare_data_splits(df)
    save_processed_splits(train_df, val_df, test_df)

    # 3. Build & fit pipeline
    pipeline = build_pipeline()
    logger.info(f"Fitting TF-IDF + Calibrated Linear SVM on {len(train_df)} training samples across {df['category'].nunique()} classes...")
    pipeline.fit(train_df["text"], train_df["category"])

    # 4. Validate threshold against validation set & out-of-scope data
    validated_threshold = validate_threshold(
        pipeline=pipeline, 
        val_df=val_df, 
        oos_path=config.DATA_RAW_DIR / "out_of_scope_samples.json"
    )

    # 5. Measure validation metrics
    val_preds = pipeline.predict(val_df["text"])
    val_acc = accuracy_score(val_df["category"], val_preds)
    logger.info(f"Validation Set Accuracy: {val_acc * 100:.2f}%")

    # 6. Save model artifact
    config.CLASSIFIER_DIR.mkdir(parents=True, exist_ok=True)
    model_artifact = {
        "pipeline": pipeline,
        "classes": pipeline.classes_.tolist(),
        "threshold": validated_threshold,
        "model_type": "TF-IDF (Word+Char n-grams) + Calibrated Linear SVM (CPU)",
        "train_samples": len(train_df),
        "validation_samples": len(val_df),
        "test_samples": len(test_df),
    }

    joblib.dump(model_artifact, config.MODEL_ARTIFACT_PATH)
    logger.info(f"Model artifact saved to {config.MODEL_ARTIFACT_PATH}")

    # Save human-readable metadata
    metadata = {
        "model_type": model_artifact["model_type"],
        "num_classes": len(model_artifact["classes"]),
        "classes": model_artifact["classes"],
        "validated_threshold": validated_threshold,
        "train_samples": len(train_df),
        "val_accuracy": round(float(val_acc), 4),
        "device": "cpu",
        "cpu_ram_friendly": True
    }
    with open(config.CLASSIFIER_DIR / "model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    return metadata


if __name__ == "__main__":
    meta = train_model()
    print("\nModel Training Complete:")
    print(json.dumps(meta, indent=2))
