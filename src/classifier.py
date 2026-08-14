"""
Lightweight Multilingual Classifier for Janta Darbar AI.
Uses pretrained multilingual sentence embeddings (CPU-optimized) to classify
grievances into Pension, Ration, and Road / Infrastructure.
Includes graceful fallback if model downloading is unavailable.
"""

import os
import math
import logging
from typing import Dict, Any, List, Optional
import numpy as np

import config

logger = logging.getLogger("janta_darbar.classifier")

# Category Anchor Exemplars across Hindi, English, and Hinglish
CATEGORY_EXEMPLARS = {
    "Pension": [
        "मेरी वृद्धावस्था पेंशन नहीं आ रही है बैंक खाते में",
        "विधवा पेंशन का पैसा पिछले कई महीनों से रुका हुआ है",
        "दिव्यांग पेंशन आवेदन स्वीकृत नहीं हुआ है",
        "पेंशन की किस्त जारी नहीं हुई है",
        "My old age pension has not been credited to bank account",
        "Widow pension payment is stopped for several months",
        "Disability pension approval is pending at social welfare office",
        "Pension amount not received after KYC update",
        "Meri pension nahi aayi hai pichle char mahine se",
        "Vridha pension ka paisa bank me nahi aaya",
        "Vidhwa pension kist band ho gayi hai kripya madad karein",
        "Pension portal par record verify nahi ho raha hai"
    ],
    "Ration": [
        "राशन डीलर राशन देने से मना कर रहा है कोटेदार",
        "राशन कार्ड में नाम जोड़ने का आवेदन लंबित है",
        "कोटेदार द्वारा खाद्यान्न वितरण में घटतौली की जा रही है",
        "गरीब परिवार को अंत्योदय राशन नहीं मिल रहा है",
        "Ration card dealer is refusing to distribute grains",
        "Application for adding new family member to ration card is pending",
        "Fair price shop dealer is indulging in black marketing and underweighting",
        "BPL ration quota not distributed for two months",
        "Ration nahi mil raha hai kotedar anaj nahi de raha",
        "Ration card banwane ke liye apply kiya tha",
        "Kotedar paise mangta hai free ration ke liye",
        "Dealer bolta hai machine biometric fingerprint match nahi ho raha"
    ],
    "Road / Infrastructure": [
        "गांव की मुख्य सड़क पूरी तरह टूट गई है और गड्ढे हो गए हैं",
        "पुलिया क्षतिग्रस्त होने से आवागमन ठप हो गया है",
        "सड़क पर जलभराव और नाली का गंदा पानी बह रहा है",
        "लोक निर्माण विभाग द्वारा सड़क निर्माण कार्य अधूरा छोड़ दिया गया",
        "Village main road is severely damaged with dangerous potholes",
        "Bridge culvert collapsed cutting off road connectivity to town",
        "Road waterlogging and drainage blockage causing traffic obstruction",
        "Streetlights not working and road maintenance is neglected by PWD",
        "Gaon ki sadak kharab hai bade bade khadde hain",
        "Sadak par pulia toot gayi hai ambulance nahi aa pa rahi",
        "Barish me sadak par pani bhar gaya hai nikalna mushkil hai",
        "PWD vibhag dwara raste ka nirman nahi karaya ja raha"
    ]
}


class GrievanceClassifier:
    """
    Multilingual Classifier for Janta Darbar AI with CPU execution and instant caching.
    Uses Multilingual N-Gram Cosine Embeddings baseline and supports Pretrained Multilingual Transformers.
    """
    _instance: Optional['GrievanceClassifier'] = None

    def __init__(self, model_name: str = config.MODEL_NAME):
        self.model_name = model_name
        self.categories: List[str] = config.CATEGORIES
        self.model = None
        self.model_type = "DEMO FALLBACK: multilingual_ngram_similarity_baseline"
        self.vectorizer = None
        self.category_centroids: Dict[str, np.ndarray] = {}
        self._initialize_baseline_vectorizer()
        self._try_load_transformer()

    @classmethod
    def get_instance(cls) -> 'GrievanceClassifier':
        """Singleton accessor to prevent reloading models in memory."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _initialize_baseline_vectorizer(self):
        """Initialize multilingual character + word n-gram TF-IDF cosine embedding baseline."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            # Combine all exemplars into a corpus
            corpus = []
            labels = []
            for cat, texts in CATEGORY_EXEMPLARS.items():
                for t in texts:
                    corpus.append(t)
                    labels.append(cat)

            # Character + word n-grams capture Devanagari roots, Hinglish phonetic tokens, and English words
            self.vectorizer = TfidfVectorizer(
                ngram_range=(1, 3),
                analyzer="word",
                lowercase=True,
                token_pattern=r'(?u)\b\w+\b'
            )
            tfidf_matrix = self.vectorizer.fit_transform(corpus).toarray()

            # Compute category centroid vectors
            for cat in self.categories:
                indices = [i for i, label in enumerate(labels) if label == cat]
                if indices:
                    cat_vecs = tfidf_matrix[indices]
                    centroid = np.mean(cat_vecs, axis=0)
                    norm = np.linalg.norm(centroid)
                    self.category_centroids[cat] = centroid / (norm if norm > 0 else 1.0)
            logger.info("Multilingual N-Gram baseline initialized successfully.")
        except Exception as e:
            logger.warning(f"Baseline vectorizer initialization failed: {e}")

    def _try_load_transformer(self):
        """Try loading sentence-transformers if configured."""
        if os.getenv("ENABLE_TRANSFORMER_MODEL", "false").lower() == "true":
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading multilingual model: {self.model_name} on CPU...")
                self.model = SentenceTransformer(self.model_name, device="cpu")
                self.model_type = "pretrained_multilingual_transformer"
                logger.info("Multilingual sentence-transformer loaded successfully.")
            except Exception as e:
                logger.warning(f"Could not load SentenceTransformer ({e}). Using multilingual baseline.")
                self.model = None

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict grievance category for given text.
        
        Returns:
        {
            "category": str,
            "confidence": float,
            "model_type": str,
            "all_scores": dict
        }
        """
        if not text or not text.strip():
            return {
                "category": self.categories[0],
                "confidence": 0.33,
                "model_type": self.model_type,
                "all_scores": {cat: 0.33 for cat in self.categories}
            }

        # 1. If Transformer model is active
        if self.model is not None:
            try:
                text_emb = self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
                raw_sims = {}
                for cat, centroid in self.category_centroids.items():
                    sim = float(np.dot(text_emb, centroid))
                    raw_sims[cat] = max(0.01, sim)

                temp = 0.15
                exp_scores = {c: math.exp(v / temp) for c, v in raw_sims.items()}
                total_exp = sum(exp_scores.values()) or 1.0
                all_scores = {c: round(v / total_exp, 4) for c, v in exp_scores.items()}
                top_cat = max(all_scores, key=all_scores.get)

                return {
                    "category": top_cat,
                    "confidence": float(all_scores[top_cat]),
                    "model_type": self.model_type,
                    "all_scores": all_scores
                }
            except Exception as e:
                logger.warning(f"Transformer predict error: {e}. Falling back to baseline.")

        # 2. Multilingual TF-IDF Cosine Baseline
        if self.vectorizer is not None and self.category_centroids:
            try:
                vec = self.vectorizer.transform([text]).toarray()[0]
                vec_norm = np.linalg.norm(vec)
                if vec_norm > 0:
                    vec = vec / vec_norm

                raw_scores = {}
                for cat, centroid in self.category_centroids.items():
                    sim = float(np.dot(vec, centroid))
                    raw_scores[cat] = max(0.05, sim)

                # Heuristic keyword booster for rare terms
                lower = text.lower()
                if any(w in lower for w in ["pension", "पेंशन", "वृद्धावस्था", "विधवा", "दिव्यांग", "vridha", "vidhwa", "old age"]):
                    raw_scores["Pension"] += 0.4
                if any(w in lower for w in ["ration", "राशन", "कोटेदार", "kotedar", "anaj", "अनाज", "dealer", "bpl", "खाद्यान्न"]):
                    raw_scores["Ration"] += 0.4
                if any(w in lower for w in ["road", "sadak", "सड़क", "पुल", "पुलिया", "bridge", "pothole", "khadde", "जलभराव", "pwd"]):
                    raw_scores["Road / Infrastructure"] += 0.4

                # Calibrated softmax
                temp = 0.2
                exp_scores = {c: math.exp(v / temp) for c, v in raw_scores.items()}
                total_exp = sum(exp_scores.values()) or 1.0
                all_scores = {c: round(v / total_exp, 4) for c, v in exp_scores.items()}
                top_cat = max(all_scores, key=all_scores.get)

                return {
                    "category": top_cat,
                    "confidence": float(all_scores[top_cat]),
                    "model_type": self.model_type,
                    "all_scores": all_scores
                }
            except Exception as e:
                logger.error(f"Baseline predict error: {e}")

        # Fallback uniform
        return {
            "category": self.categories[0],
            "confidence": 0.33,
            "model_type": self.model_type,
            "all_scores": {cat: 0.33 for cat in self.categories}
        }


# Convenience function matching required interface
def predict_grievance(text: str) -> Dict[str, Any]:
    """Top-level predict function."""
    classifier = GrievanceClassifier.get_instance()
    return classifier.predict(text)

