"""
Configuration module for Janta Darbar AI.
Manages file paths, model parameters, OCR languages, and server configurations.
"""

import os
from pathlib import Path
from typing import List

# Base Project Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = BASE_DIR / "models"
CLASSIFIER_DIR = MODELS_DIR / "classifier"
FRONTEND_DIR = BASE_DIR / "frontend"

# Ensure directories exist
for directory in [DATA_RAW_DIR, DATA_PROCESSED_DIR, CLASSIFIER_DIR, FRONTEND_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# NLP & Classifier Settings
# Using lightweight multilingual CPU-compatible model (~118M params)
MODEL_NAME = os.getenv(
    "MODEL_NAME", 
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)
DEVICE = os.getenv("DEVICE", "cpu")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.40"))

# Target Categories for Day-1 Prototype
CATEGORIES: List[str] = [
    "Pension",
    "Ration",
    "Road / Infrastructure",
]

# OCR Settings
OCR_LANGUAGES: List[str] = [
    lang.strip() for lang in os.getenv("OCR_LANGUAGES", "hi,en").split(",")
]
ENABLE_IMAGE_ENHANCEMENT = os.getenv("ENABLE_IMAGE_ENHANCEMENT", "true").lower() == "true"

# Server Settings
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_RELOAD = os.getenv("API_RELOAD", "false").lower() == "true"
