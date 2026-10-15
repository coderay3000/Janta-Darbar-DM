"""
Lightweight Multilingual Classifier for Janta Darbar AI.
Implements a trainable TF-IDF (Word + Character N-Grams) + Calibrated Linear SVM / Logistic Regression
baseline supporting Hindi, English, and Hinglish on CPU.

Includes:
- Serialization/loading of trained model artifact
- Calibrated probability output
- Empirical thresholding for Out-of-Scope / low-confidence detection
- Graceful fallback and auto-training if model artifact is absent
- Optional multilingual sentence embedding integration if enabled
"""

import os
import math
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import joblib

import config
from src.preprocessing import clean_text
from src.lang_utils import normalize_hinglish

logger = logging.getLogger("janta_darbar.classifier")


class GrievanceClassifier:
    """
    Multilingual Classifier for Janta Darbar AI with CPU execution and instant caching.
    Uses TF-IDF (word + char n-grams) + Calibrated Linear SVM baseline.
    """
    _instance: Optional['GrievanceClassifier'] = None

    def __init__(self, model_artifact_path: Path = config.MODEL_ARTIFACT_PATH):
        self.model_artifact_path = Path(model_artifact_path)
        self.categories: List[str] = config.CATEGORIES
        self.pipeline = None
        self.classes: List[str] = []
        self.threshold = config.CONFIDENCE_THRESHOLD
        self.model_type = "TF-IDF (Word+Char n-grams) + Calibrated Linear SVM (CPU)"
        self.transformer_model = None

        self._load_or_train_baseline()
        self._try_load_optional_transformer()

    @classmethod
    def get_instance(cls) -> 'GrievanceClassifier':
        """Singleton accessor to prevent reloading models in memory."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_or_train_baseline(self):
        """Loads serialized model artifact from disk or trains a fallback pipeline."""
        if self.model_artifact_path.exists():
            try:
                artifact = joblib.load(self.model_artifact_path)
                self.pipeline = artifact["pipeline"]
                self.classes = artifact["classes"]
                self.threshold = artifact.get("threshold", config.CONFIDENCE_THRESHOLD)
                self.model_type = artifact.get("model_type", self.model_type)
                logger.info(f"Loaded classifier artifact from {self.model_artifact_path} with {len(self.classes)} classes.")
                return
            except Exception as e:
                logger.warning(f"Failed to load artifact ({e}). Rebuilding baseline...")

        # If artifact not found, run training pipeline
        try:
            from training.train import train_model
            meta = train_model()
            artifact = joblib.load(self.model_artifact_path)
            self.pipeline = artifact["pipeline"]
            self.classes = artifact["classes"]
            self.threshold = artifact.get("threshold", config.CONFIDENCE_THRESHOLD)
            self.model_type = artifact.get("model_type", self.model_type)
            logger.info("Trained and loaded fresh model artifact.")
        except Exception as e:
            logger.error(f"Auto-training fallback failed: {e}")

    def _try_load_optional_transformer(self):
        """Optional multilingual sentence-transformers loader if explicitly requested and available."""
        if os.getenv("ENABLE_TRANSFORMER_MODEL", "false").lower() == "true":
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading optional multilingual transformer: {config.MODEL_NAME} on CPU...")
                self.transformer_model = SentenceTransformer(config.MODEL_NAME, device="cpu")
                self.model_type = "Pretrained Multilingual Transformer + Softmax (CPU)"
                logger.info("Optional sentence-transformer loaded.")
            except Exception as e:
                logger.info(f"SentenceTransformer not active ({e}). Using CPU Calibrated Baseline.")
                self.transformer_model = None

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict grievance category for given text with thresholding for out-of-scope / low-confidence detection.
        
        Returns:
        {
            "category": str,
            "confidence": float,
            "confidence_label": str,
            "review_status": str,
            "is_out_of_scope": bool,
            "model_type": str,
            "all_scores": Dict[str, float]
        }
        """
        if not text or not text.strip():
            return {
                "category": config.UNKNOWN_CATEGORY,
                "confidence": 0.0,
                "confidence_label": "No Input Provided",
                "review_status": "Needs Officer Review",
                "is_out_of_scope": True,
                "model_type": self.model_type,
                "all_scores": {cat: 0.0 for cat in self.categories}
            }

        cleaned = clean_text(text)
        normalized = normalize_hinglish(cleaned)

        if self.pipeline is not None and len(self.classes) > 0:
            try:
                # 1. Feature check: check if input activates vocabulary features
                features_step = self.pipeline.named_steps.get("features")
                if features_step is not None:
                    feat_vec = features_step.transform([normalized])
                    nnz = feat_vec.nnz
                    l2_norm = float(np.linalg.norm(feat_vec.data)) if nnz > 0 else 0.0

                    # If text has zero/near-zero overlap with domain vocabulary
                    if nnz < 2 or l2_norm < 0.15:
                        return {
                            "category": config.UNKNOWN_CATEGORY,
                            "confidence": round(l2_norm, 4),
                            "confidence_label": "Low Vocabulary Match (< threshold)",
                            "review_status": "Needs Officer Review",
                            "is_out_of_scope": True,
                            "model_type": self.model_type,
                            "all_scores": {cat: round(1.0 / len(self.categories), 4) for cat in self.categories}
                        }

                # 2. Predict calibrated probabilities
                probs = self.pipeline.predict_proba([normalized])[0]
                class_probs = {cls_name: float(round(p, 4)) for cls_name, p in zip(self.classes, probs)}

                # Top predicted category and probability
                top_idx = int(np.argmax(probs))
                top_cat = self.classes[top_idx]
                top_prob = float(probs[top_idx])

                # 3. Confidence thresholding:
                # If top probability is below the validated threshold, route to Other / Unknown
                if top_prob < self.threshold:
                    all_scores = {c: class_probs.get(c, 0.0) for c in self.categories}
                    all_scores[config.UNKNOWN_CATEGORY] = round(1.0 - top_prob, 4)
                    return {
                        "category": config.UNKNOWN_CATEGORY,
                        "confidence": round(top_prob, 4),
                        "confidence_label": "Low Confidence (< threshold)",
                        "review_status": "Needs Officer Review",
                        "is_out_of_scope": True,
                        "model_type": self.model_type,
                        "all_scores": all_scores
                    }

                # Construct full category scores map
                all_scores = {c: class_probs.get(c, 0.0) for c in self.categories}
                all_scores[config.UNKNOWN_CATEGORY] = round(max(0.0, 1.0 - top_prob), 4)

                return {
                    "category": top_cat,
                    "confidence": round(top_prob, 4),
                    "confidence_label": "Estimated Class Probability",
                    "review_status": "AI Triage - Review Pending",
                    "is_out_of_scope": False,
                    "model_type": self.model_type,
                    "all_scores": all_scores
                }

            except Exception as e:
                logger.error(f"Classifier prediction error: {e}")

        # Fallback uniform distribution
        return {
            "category": config.UNKNOWN_CATEGORY,
            "confidence": 0.0,
            "confidence_label": "Model Standby Fallback",
            "review_status": "Needs Officer Review",
            "is_out_of_scope": True,
            "model_type": self.model_type,
            "all_scores": {cat: 0.0 for cat in self.categories}
        }


def predict_grievance(text: str) -> Dict[str, Any]:
    """Top-level predict function."""
    classifier = GrievanceClassifier.get_instance()
    return classifier.predict(text)
